local root = arg[1] or "."
package.path = root .. "/src/?.lua;" .. package.path

local BigInt = require("bigint")
local M = BigInt.from("170141183460469231731687303715884105727")
local TEN_84 = BigInt.pow(BigInt.from(10), 84)

local function check(value, divisor, label)
    local input = BigInt.from(value)
    local mod = BigInt.from(divisor)
    local inputBefore, modBefore = tostring(input), tostring(mod)
    local _, expected = BigInt.divmodFloor(input, mod)
    local actual = BigInt.mod(input, mod)

    assert(tostring(actual) == tostring(expected), label .. ": rès diferan")
    assert(BigInt.compare(actual, 0) >= 0, label .. ": rès negatif")
    assert(BigInt.compare(actual, mod) < 0, label .. ": rès pa nan entèval la")
    assert(not rawequal(actual, input), label .. ": rezilta a pataje objè antre a")
    assert(tostring(input) == inputBefore, label .. ": antre a chanje")
    assert(tostring(mod) == modBefore, label .. ": divizè a chanje")

    local operatorResult = BigInt.from(value) % BigInt.from(divisor)
    assert(tostring(operatorResult) == tostring(expected), label .. ": operatè % diferan")
end

local fixed = {
    {BigInt.from(0), "zewo"},
    {BigInt.from(1), "inite"},
    {BigInt.sub(M, 1), "M-1"},
    {BigInt.from(M), "M"},
    {BigInt.add(M, 1), "M+1"},
    {BigInt.sub(BigInt.mul(M, 2), 1), "2M-1"},
    {BigInt.mul(M, 2), "2M"},
    {BigInt.add(BigInt.mul(M, 2), 1), "2M+1"},
    {BigInt.sub(TEN_84, 1), "10^84-1"}
}
for _, item in ipairs(fixed) do
    check(item[1], M, item[2])
end

-- 96 valè repwodiktib, chak ak 12 chif baz ki pi enpòtan yo.
local state = 104729
local function next_limb()
    state = (state * 48271) % 2147483647
    return state % BigInt.BASE
end
for sample = 1, 96 do
    local limbs = {}
    for i = 1, 12 do
        limbs[i] = next_limb()
    end
    if limbs[12] == 0 then
        limbs[12] = 1
    end
    local parts = {tostring(limbs[12])}
    for i = 11, 1, -1 do
        parts[#parts + 1] = string.format("%07d", limbs[i])
    end
    check(table.concat(parts), M, "valè detèminis " .. sample)
end

-- Ka sa yo dwe rete sou divizyon istorik la.
check(BigInt.neg(BigInt.add(M, 1)), M, "nimeratè negatif")
check(TEN_84, M, "limit 10^84 la")
check(BigInt.from("123456789012345678901234567890"), 720, "lòt divizè")
check(BigInt.from("-123456789012345678901234567890"), 720, "lòt divizè ak negatif")

local okZero, errorZero = pcall(BigInt.mod, 1, 0)
assert(not okZero and tostring(errorZero):find("Divizè a dwe yon BigInt pozitif", 1, true),
    "kategori erè divizè zewo a chanje")
local okNegative, errorNegative = pcall(BigInt.mod, 1, -1)
assert(not okNegative and tostring(errorNegative):find("Divizè a dwe yon BigInt pozitif", 1, true),
    "kategori erè divizè negatif la chanje")

print("PASS Barrett modulo: fwontyè, 96 valè repwodiktib, fallback, alias ak operatè %")
