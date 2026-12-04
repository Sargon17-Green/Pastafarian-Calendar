local BigInt = require("bigint")
local SavePatch = require("save_patch")

local PostStir12 = {}
local MODULUS = BigInt.from("170141183460469231731687303715884105727")
local PERMUTATION_BLOCKS = {120,24,6,2,1,1}
local STIR_COUNT = 12

local function wrap1(position)
    return ((position - 1) % 6) + 1
end

local function copySix(source)
    assert(type(source) == "table", "postStir12 bowls must be a table")
    local count = 0
    for key in pairs(source) do
        assert(type(key) == "number" and math.type(key) == "integer"
            and key >= 1 and key <= 6,
            "postStir12 requires exactly six dense bowl IDs")
        count = count + 1
    end
    assert(count == 6, "postStir12 requires exactly six dense bowls")

    local out = {}
    for id = 1,6 do
        assert(source[id] ~= nil, "postStir12 missing bowl " .. id)
        local value = BigInt.from(source[id])
        assert(BigInt.compare(value, BigInt.from(1)) >= 0
            and BigInt.compare(value, MODULUS) <= 0,
            "postStir12 bowl outside SAVE range")
        out[id] = value
    end
    return out
end

local function permutationUnrank1(rank1)
    assert(type(rank1) == "number" and math.type(rank1) == "integer"
        and rank1 >= 1 and rank1 <= 720,
        "postStir12 permutation rank outside 1..720")
    local rank0 = rank1 - 1
    local remaining = {1,2,3,4,5,6}
    local order = {}
    for position = 1,6 do
        local block = PERMUTATION_BLOCKS[position]
        local quotient = rank0 // block
        rank0 = rank0 % block
        local selected = quotient + 1
        assert(selected >= 1 and selected <= #remaining,
            "postStir12 factoradic selection outside remaining IDs")
        order[position] = table.remove(remaining, selected)
    end
    assert(rank0 == 0 and #remaining == 0,
        "postStir12 factoradic remainder")
    return order
end

function PostStir12.execute(bowls)
    local current = copySix(bowls)
    for stir = 1,STIR_COUNT do
        local old = copySix(current)
        local saved = BigInt.from(0)
        for id = 1,6 do
            saved = BigInt.add(saved, old[id])
        end
        saved = SavePatch.savePatch(
            BigInt.add(saved, BigInt.from(149 * stir)))

        local permutationResidue = BigInt.mod(
            BigInt.sub(saved, BigInt.from(1)), BigInt.from(720))
        local permutationRank = BigInt.toNumber(permutationResidue) + 1
        local order = permutationUnrank1(permutationRank)
        local nextBowls = {}

        for position = 1,6 do
            local id = order[position]
            local previousId = order[wrap1(position - 1)]
            local nextId = order[wrap1(position + 1)]
            local s = BigInt.add(old[id],
                BigInt.mulSmall(old[previousId], 3))
            s = BigInt.add(s, BigInt.mulSmall(old[nextId], 5))
            s = BigInt.add(s, saved)
            s = BigInt.add(s, BigInt.from(stir))
            s = BigInt.add(s, BigInt.from(position * position))

            local square = BigInt.mul(s, s)
            local neighborProduct = BigInt.mul(old[previousId], old[nextId])
            local crossTerm = BigInt.mulSmall(neighborProduct, 7)
            nextBowls[id] = SavePatch.savePatch(
                BigInt.add(square, crossTerm))
        end
        current = copySix(nextBowls)
    end
    return copySix(current)
end

return PostStir12
