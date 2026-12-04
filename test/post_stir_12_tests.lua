local BigInt = require("bigint")
local PostStir12 = require("post_stir_12")
local Spaghetti = require("spaghetti")
local Oracle = require("normative_oracle")

local M = BigInt.from("170141183460469231731687303715884105727")
local VECTORS = {
    {
        {"1","2","3","4","5","6"},
        {
            "141132694112953656784802743599690311793",
            "136632892414948082655633411464102794505",
            "134404201440819867177248219965286133396",
            "114290835991731114228285355792902410488",
            "133747246005993698450862842763676230984",
            "38641804819033612619357638081595297714"
        }
    },
    {
        {
            "170141183460469231731687303715884105727",
            "170141183460469231731687303715884105726",
            "170141183460469231731687303715884105725",
            "170141183460469231731687303715884105724",
            "170141183460469231731687303715884105723",
            "170141183460469231731687303715884105722"
        },
        {
            "84065979668192736449062654737808026251",
            "70472506057778362932314375543125972341",
            "22823815200116691257141527849208083212",
            "114086716519950432128018273832807300116",
            "121346419682622124142587816780792762679",
            "123689375669887229614327900707348108979"
        }
    },
    {
        {"17","19","23","29","31","37"},
        {
            "96204404811462190804268557080293461368",
            "44317044798080865053088884497079416751",
            "158937052172343466809483374816040107577",
            "123333636523177510324760481465041637446",
            "15065544770587236671726501933619785656",
            "77600947917572836702378305055293287890"
        }
    },
    {
        {
            "170141183460469231731687303715884105707",
            "170141183460469231731687303715884105697",
            "170141183460469231731687303715884105687",
            "170141183460469231731687303715884105677",
            "170141183460469231731687303715884105667",
            "170141183460469231731687303715884105657"
        },
        {
            "131876404325417473722251473094662574561",
            "131252544904592833968079182223550774140",
            "166771782707541664124184273094662574561",
            "164924989109155883544828024227534069683",
            "60353757608754436100955581153439463587",
            "93826373172231662258097888481975976644"
        }
    },
    {
        {
            "1","170141183460469231731687303715884105727",
            "2","170141183460469231731687303715884105726",
            "3","170141183460469231731687303715884105725"
        },
        {
            "124351642915574612105488320655158173358",
            "160153833137361053329002231608642135230",
            "167203079337975070850459614697556527286",
            "57779916309299525861635554658636635810",
            "32800817217348349215860717555339561107",
            "15073945759331907726821251163335665572"
        }
    },
    {
        {
            "170141183460469231731687303715884105727",
            "170141183460469231731687303715884105727",
            "170141183460469231731687303715884105727",
            "170141183460469231731687303715884105727",
            "170141183460469231731687303715884105727",
            "170141183460469231731687303715884105727"
        },
        {
            "118711611973959147398066957618065279347",
            "68681099124130692617726754186190047786",
            "166919369426147838398535778128271044336",
            "122873304040457792562001736503154841609",
            "11401415815579080788172623766402584930",
            "16074621286376611820119817925793550722"
        }
    }
}

local function toBigVector(strings)
    local out = {}
    for i = 1,6 do out[i] = BigInt.from(strings[i]) end
    return out
end

local function copyBigVector(values)
    local out = {}
    for i = 1,6 do out[i] = BigInt.from(values[i]) end
    return out
end

local function assertBigVector(actual, expected, label)
    assert(type(actual) == "table" and actual[7] == nil,
        label .. ": output must contain exactly six bowls")
    for i = 1,6 do
        assert(BigInt.compare(actual[i], BigInt.from(expected[i])) == 0,
            label .. ": mismatch at bowl " .. i)
        assert(BigInt.compare(actual[i], BigInt.from(1)) >= 0
            and BigInt.compare(actual[i], M) <= 0,
            label .. ": bowl outside SAVE range")
    end
end

local function assertOrder(actual, expected, label)
    assert(type(actual) == "table" and #actual == 6 and actual[7] == nil,
        label .. ": order must contain six IDs")
    local seen = {}
    for i = 1,6 do
        local id = actual[i]
        assert(type(id) == "number" and math.type(id) == "integer"
            and id >= 1 and id <= 6 and not seen[id],
            label .. ": order is not a permutation")
        seen[id] = true
        assert(id == expected[i], label .. ": order mismatch at position " .. i)
    end
end

local inputs = {}
for index, fixture in ipairs(VECTORS) do
    local input = toBigVector(fixture[1])
    local before = copyBigVector(input)
    local direct = PostStir12.execute(input)
    local public = Spaghetti.postStir12Spaghetti(input)
    local oracle = Oracle.postStir12(copyBigVector(input))
    assertBigVector(direct, fixture[2], "direct fixture " .. index)
    assertBigVector(public, fixture[2], "public fixture " .. index)
    for id = 1,6 do
        assert(BigInt.compare(oracle[id], fixture[2][id]) == 0,
            "normative oracle mismatch in fixture " .. index .. " bowl " .. id)
        assert(BigInt.compare(input[id], before[id]) == 0,
            "input mutated in fixture " .. index)
        assert(direct[id] ~= input[id] and public[id] ~= input[id],
            "output aliases input in fixture " .. index)
    end
    inputs[index] = input
end

local a1 = Spaghetti.postStir12Spaghetti(inputs[1])
Spaghetti.postStir12Spaghetti(inputs[2])
local a2 = Spaghetti.postStir12Spaghetti(inputs[1])
for id = 1,6 do
    assert(BigInt.compare(a1[id], a2[id]) == 0,
        "A/B/A determinism failed at bowl " .. id)
end

local invalidInputs = {
    {1,2,3,4,5},
    {1,2,3,4,5,6,7},
    {1,2,3,4,5,0},
    {1,2,3,4,5,-1},
    {1,2,3,4,5,BigInt.add(M, BigInt.from(1))},
    {[1]=1,[2]=2,[3]=3,[4]=4,[5]=5,[6]=6,extra=7}
}
for index, invalid in ipairs(invalidInputs) do
    local ok = pcall(Spaghetti.postStir12Spaghetti, invalid)
    assert(not ok, "invalid input accepted: " .. index)
end
assert(not pcall(Spaghetti.postStir12Spaghetti, nil),
    "nil input must be rejected")

local foundation = Oracle.FOUNDATION_DAY
local saucePairs = {
    {foundation, foundation},
    {foundation, foundation + 1},
    {foundation, foundation - 1}
}
for index, pair in ipairs(saucePairs) do
    local actual = Spaghetti.sauceSpaghetti(pair[1], pair[2])
    local expected = Oracle.sauce(pair[1], pair[2])
    assertBigVector(actual.bowls, expected.bowls, "sauce bowls " .. index)
    assertOrder(actual.orderAtDrop46, expected.orderAtDrop46,
        "sauce drop46 order " .. index)
end

print("POSTSTIR12_PRODUCTION_DIFFERENTIAL=PASS vectors=6/6")
print("POSTSTIR12_INDEPENDENT_FIXTURES=PASS vectors=6/6")
print("POSTSTIR12_STATE_ISOLATION=PASS ABA=1 input_immutable=6/6")
print("POSTSTIR12_INVALID_INPUTS=REJECTED " .. (#invalidInputs + 1) .. "/" .. (#invalidInputs + 1))
print("SAUCE_POSTSTIR12_ORACLE_DIFFERENTIAL=PASS pairs=3/3")
