local root = arg[1] or "."
package.path = root .. "/src/?.lua;" ..
               root .. "/qa/scroll-double-subtract/?.lua;" ..
               package.path

local B = require("bigint")
local QA = require("double_subtract")
local LegacySave = require("legacy_save")
local SavePatch = require("save_patch")
local LegacyChoice = require("legacy_biased_choice")
local ShortChoicePatch = require("short_choice_patch")

local ZERO = B.from(0)
local ONE = B.from(1)
local M = B.from("170141183460469231731687303715884105727")
local checked = 0

local function eq(actual, expected, label)
    assert(B.compare(actual, expected) == 0,
           label .. ": " .. tostring(actual) .. " pa egal " .. tostring(expected))
end

local function checkTrace(input, modulus, remainder, trace, label)
    assert(trace.method == "DOUBLING_DESCENDING_SUBTRACTION",
           label .. ": metòd tras la pa kòrèk")
    assert(trace.input == tostring(input), label .. ": antre tras la pa kòrèk")
    assert(trace.modulus == tostring(modulus), label .. ": divizè tras la pa kòrèk")

    local magnitude = B.abs(input)
    assert(B.compare(trace.nextPower, magnitude) > 0,
           label .. ": pwochen miltip la pa depase valè absoli a")

    local powers = trace.doublingMultiples
    local steps = trace.descendingSteps
    assert(type(powers) == "table" and type(steps) == "table",
           label .. ": lis tras la manke")
    assert(#steps == #powers, label .. ": kantite etap yo pa koresponn")

    if #powers == 0 then
        eq(trace.nextPower, modulus, label .. " pwochen miltip san lis")
    else
        eq(powers[1], modulus, label .. " premye miltip")
        for i = 2, #powers do
            eq(powers[i], B.mulSmall(B.from(powers[i - 1]), 2),
               label .. " doubman " .. tostring(i))
        end
        eq(trace.nextPower, B.mulSmall(B.from(powers[#powers]), 2),
           label .. " pwochen doubman")
        assert(B.compare(powers[#powers], magnitude) <= 0,
               label .. ": dènye miltip la twò gwo")
    end

    local remaining = B.from(magnitude)
    for i, step in ipairs(steps) do
        local multiple = B.from(step.multiple)
        local expectedMultiple = B.from(powers[#powers - i + 1])
        eq(multiple, expectedMultiple, label .. " lòd desandan")
        eq(step.before, remaining, label .. " rès anvan etap")

        if step.taken then
            assert(B.compare(remaining, multiple) >= 0,
                   label .. ": soustraksyon san ase rès")
            remaining = B.sub(remaining, multiple)
            eq(step.after, remaining, label .. " rès apre soustraksyon")
        else
            assert(B.compare(remaining, multiple) < 0,
                   label .. ": miltip ki te sote a te kapab soustrè")
            eq(step.after, remaining, label .. " rès apre sote")
        end
    end

    eq(remaining, trace.absoluteRemainder, label .. " rès absoli")
    eq(remainder, trace.euclideanRemainder, label .. " rès Eklidyen")
    assert(B.compare(remainder, ZERO) >= 0 and
           B.compare(remainder, modulus) < 0,
           label .. ": rès la pa nan entèval [0,m)")
    local expectedCorrection =
        B.compare(input, ZERO) < 0 and
        not B.from(trace.absoluteRemainder):isZero()
    assert(trace.signCorrection == expectedCorrection,
           label .. ": koreksyon siy la pa kòrèk")
end

local function checkCase(value, modulus, label)
    local input = B.from(value)
    local divisor = B.from(modulus)
    local inputBefore = tostring(input)
    local divisorBefore = tostring(divisor)

    local candidate, trace = QA.remainder(input, divisor)
    local oracle = B.mod(input, divisor)
    eq(candidate, oracle, label .. " oracle BigInt.mod")
    checkTrace(input, divisor, candidate, trace, label)

    local saveAnswer, saveTrace = QA.save(input, divisor)
    local expectedSave = oracle:isZero() and divisor or oracle
    eq(saveAnswer, expectedSave, label .. " SAVE")
    assert(saveTrace.saveZeroCorrection == oracle:isZero(),
           label .. ": makè koreksyon zewo a pa kòrèk")

    assert(tostring(input) == inputBefore, label .. ": fonksyon an modifye antre a")
    assert(tostring(divisor) == divisorBefore, label .. ": fonksyon an modifye divizè a")
    checked = checked + 1
    return candidate, saveAnswer
end

local function checkProductionSave(value, label)
    local input = B.from(value)
    local ordinary = B.mod(input, M)
    local expectedSave = ordinary:isZero() and M or ordinary

    local legacyResult = LegacySave.oldRemainder(input)
    eq(legacyResult, ordinary, label .. " LegacySave.oldRemainder")
    eq(SavePatch.savePatch(input), expectedSave, label .. " SavePatch.savePatch")

    local legacyRun, legacyContext = LegacySave.execute(input)
    eq(legacyRun, ordinary, label .. " LegacySave.execute")
    assert(legacyContext.mode == "STAGE_02_DISCOVERY_01" and
           legacyContext.status == "LEGACY_RETURNED" and
           legacyContext.commitToken == 1 and
           #legacyContext.branchTrace == 1 and
           legacyContext.pendingSemanticState == nil and
           legacyContext.rollbackSnapshot == nil,
           label .. ": eta/tras LEGACY_SAVE chanje")
    assert(legacyContext.semanticState.source == "REGULAR_MOD" and
           legacyContext.metrics["legacy.save.calls"] == 1 and
           legacyContext.diagnostics[1].code == "REGULAR_MOD_INSTEAD_OF_SAVE",
           label .. ": prèv LEGACY_SAVE chanje")

    local patched, patchContext = SavePatch.execute(input)
    eq(patched, expectedSave, label .. " SavePatch.execute")
    local correction = ordinary:isZero() and "ZERO_TO_M" or "UNCHANGED"
    local diagnostic = ordinary:isZero() and
                       "PATCH_01_ZERO_TO_M" or "PATCH_01_PASSTHROUGH"
    assert(patchContext.mode == "STAGE_03_PATCH_01" and
           patchContext.status == "PATCH_RETURNED" and
           patchContext.commitToken == 2 and
           #patchContext.branchTrace == 2 and
           patchContext.pendingSemanticState == nil and
           patchContext.rollbackSnapshot == nil,
           label .. ": eta/tras PATCH 01 chanje")
    assert(patchContext.semanticState.source == "SAVE_PATCH_01" and
           patchContext.semanticState.correction == correction and
           patchContext.metrics["legacy.save.calls"] == 1 and
           patchContext.metrics["save.patch.calls"] == 1 and
           patchContext.diagnostics[2].code == diagnostic,
           label .. ": semantik/metrik PATCH 01 chanje")
    if ordinary:isZero() then
        assert(patchContext.metrics["save.patch.zeroFixes"] == 1,
               label .. ": kontè koreksyon zewo a manke")
    end
end

-- Ka limit pou M pwodiksyon an; chak antre teste nan toude siy yo.
local twiceM = B.mulSmall(M, 2)
local threeM = B.mulSmall(M, 3)
local fourM = B.mulSmall(M, 4)
local fiveM = B.mulSmall(M, 5)
local squareM = B.mul(M, M)
local fifthM = B.pow(M, 5)
local fixed = {
    ZERO, ONE, B.from(-1), B.sub(M, ONE), M, B.add(M, ONE),
    B.sub(twiceM, ONE), twiceM, B.add(twiceM, ONE),
    B.sub(threeM, ONE), threeM, B.add(threeM, ONE),
    B.sub(fourM, ONE), fourM, B.add(fourM, ONE),
    B.add(fiveM, B.from(17)), B.sub(squareM, ONE), squareM,
    B.add(squareM, ONE), B.add(fifthM, B.from(123456789))
}
for i, value in ipairs(fixed) do
    checkCase(value, M, "M ka pozitif " .. tostring(i))
    checkCase(B.neg(value), M, "M ka negatif " .. tostring(i))
end

local smallModuli = {
    "1", "2", "3", "7", "9", "10", "9999999",
    "10000000", "10000001", "18446744073709551615",
    "18446744073709551617"
}
for i, textModulus in ipairs(smallModuli) do
    local modulus = B.from(textModulus)
    local twice = B.mulSmall(modulus, 2)
    local three = B.mulSmall(modulus, 3)
    local values = {
        ZERO, ONE, B.from(-1), B.sub(modulus, ONE), modulus,
        B.add(modulus, ONE), B.sub(twice, ONE), twice,
        B.add(twice, ONE), B.add(three, B.from(17)),
        B.neg(B.add(three, B.from(17))),
        B.from("10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000123")
    }
    for j, value in ipairs(values) do
        checkCase(value, modulus,
                  "divizè jeneral " .. tostring(i) .. " ka " .. tostring(j))
    end
end

-- Verifye ke SAVE ki baze sou nouvo metòd la ta bay menm repons ak API aktyèl la.
local streamSeeds = {ONE, B.sub(M, ONE), M}
local streamPositions = {
    ZERO, ONE, B.from(2), B.sub(M, ONE), M, B.add(M, ONE),
    B.add(twiceM, B.from(17))
}
local wideN = B.add(B.pow(B.from(2), 126), ONE)
local largeRejected = B.sub(M, wideN)
streamPositions[#streamPositions + 1] = B.sub(largeRejected, ONE)
streamPositions[#streamPositions + 1] = largeRejected
streamPositions[#streamPositions + 1] = B.add(largeRejected, ONE)

local streamChecks = 0
for _, seed in ipairs(streamSeeds) do
    for _, step in ipairs({-1, 1}) do
        for _, index in ipairs(streamPositions) do
            local input = B.add(seed, B.mulSmall(index, step))
            local candidateSave = QA.save(input, M)
            local existingSave = LegacyChoice.answerAt(seed, step, index)
            eq(candidateSave, existingSave, "PATCH 13 repons SAVE")
            streamChecks = streamChecks + 1
        end
    end
end

-- PATCH 13: verifye yon sote rejè kontig ki pi gwo pase 2^64.
local rank, patchContext = ShortChoicePatch.execute(M, -1, wideN)
eq(rank, wideN, "PATCH 13 gwo sote rank")
assert(patchContext.mode == "STAGE_27_PATCH_13" and
       patchContext.status == "PATCH_SHORT_CHOICE_COMPLETE" and
       patchContext.commitToken == 3 and
       #patchContext.branchTrace == 3 and
       patchContext.pendingSemanticState == nil and
       patchContext.rollbackSnapshot == nil,
       "PATCH 13: eta oswa tras piblik la chanje")
assert(patchContext.legacyChoiceSemanticState.source ==
       "LEGACY_DIRECT_MODULO_WITHOUT_REJECTION" and
       patchContext.semanticState.source ==
       "PATCH_13_ACCEPTANCE_REJECTION_SHORT" and
       patchContext.semanticState.legacyCallPreserved == true and
       patchContext.semanticState.shortPathOnly == true,
       "PATCH 13: tras istorik oswa semantik korije a chanje")
eq(patchContext.semanticState.logicallyRejectedCountDecimal,
   largeRejected, "PATCH 13 kantite rejè")
eq(patchContext.semanticState.acceptedAnswerDecimal,
   wideN, "PATCH 13 repons aksepte")
eq(patchContext.semanticState.correctedRankDecimal,
   wideN, "PATCH 13 rank korije")
assert(B.compare(largeRejected, B.pow(B.from(2), 64)) > 0 and
       patchContext.semanticState.usedContiguousRejectionSkip == true and
       patchContext.semanticState.checkedRejectedSamples == 64,
       "PATCH 13 gwo sote a pa te pwouve")
assert(patchContext.branchTrace[1] == "LEGACY_REPLY_STREAM" and
       patchContext.branchTrace[2] == "LEGACY_BIASED_MODULO_PICK" and
       patchContext.branchTrace[3] == "SHORT_CHOICE_REJECTION_PATCH" and
       patchContext.diagnostics[1].code == "DISCOVERY_13_VALID_SAVE_REPLY_STREAM" and
       patchContext.diagnostics[2].code == "DISCOVERY_13_SKIPS_ACCEPTANCE_LIMIT" and
       patchContext.diagnostics[3].code == "PATCH_13_ACCEPTANCE_THRESHOLD_AND_REJECTION",
       "PATCH 13: tras etap yo pa konsève")

-- Divizè ki pa pozitif pa dwe antre nan pwosedi a.
assert(not pcall(function() QA.remainder(5, 0) end),
       "QA a te aksepte divizè zewo")
assert(not pcall(function() QA.remainder(5, -3) end),
       "QA a te aksepte divizè negatif")

print("PASS QA doubman/soustraksyon; ka=" .. tostring(checked) ..
      "; pozisyon PATCH13=" .. tostring(streamChecks) ..
      "; gwo rejè=" .. tostring(largeRejected))
