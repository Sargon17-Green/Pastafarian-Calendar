local BigInt = require("bigint")

local QA = {}
local ZERO = BigInt.from(0)

-- Rès la sòti nan doubman miltip divizè a, apre sa soustraksyon desandan.
function QA.remainder(value, modulus)
    local input = BigInt.from(value)
    local divisor = BigInt.from(modulus)

    assert(BigInt.compare(divisor, ZERO) > 0,
           "Divizè QA a dwe yon antye pozitif")

    local inputSign = BigInt.compare(input, ZERO)
    local magnitude = BigInt.abs(input)
    local powers = {}
    local current = BigInt.from(divisor)

    while BigInt.compare(current, magnitude) <= 0 do
        powers[#powers + 1] = BigInt.from(current)
        current = BigInt.mulSmall(current, 2)
    end

    local remaining = BigInt.from(magnitude)
    local descending = {}

    for i = #powers, 1, -1 do
        local multiple = BigInt.from(powers[i])
        local before = BigInt.from(remaining)
        local taken = BigInt.compare(remaining, multiple) >= 0

        if taken then
            remaining = BigInt.sub(remaining, multiple)
        end

        descending[#descending + 1] = {
            multiple = tostring(multiple),
            before = tostring(before),
            taken = taken,
            after = tostring(remaining)
        }
    end

    local absoluteRemainder = BigInt.from(remaining)
    local euclideanRemainder = BigInt.from(absoluteRemainder)
    local signCorrection = false

    if inputSign < 0 and not absoluteRemainder:isZero() then
        euclideanRemainder = BigInt.sub(divisor, absoluteRemainder)
        signCorrection = true
    end

    local doublingMultiples = {}
    for i = 1, #powers do
        doublingMultiples[i] = tostring(powers[i])
    end

    local trace = {
        method = "DOUBLING_DESCENDING_SUBTRACTION",
        input = tostring(input),
        modulus = tostring(divisor),
        inputSign = inputSign,
        absoluteInput = tostring(magnitude),
        doublingMultiples = doublingMultiples,
        nextPower = tostring(current),
        descendingSteps = descending,
        absoluteRemainder = tostring(absoluteRemainder),
        signCorrection = signCorrection,
        euclideanRemainder = tostring(euclideanRemainder)
    }

    return BigInt.from(euclideanRemainder), trace
end

-- SAVE pa menm bagay ak rès òdinè a: zewo vin M.
function QA.save(value, modulus)
    local divisor = BigInt.from(modulus)
    local remainder, trace = QA.remainder(value, divisor)
    local zeroCorrection = remainder:isZero()
    local answer

    if zeroCorrection then
        answer = BigInt.from(divisor)
    else
        answer = BigInt.from(remainder)
    end

    trace.saveValue = tostring(answer)
    trace.saveZeroCorrection = zeroCorrection
    return answer, trace
end

return QA
