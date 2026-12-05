use BigInteger;
use ExactMath only FOUNDATION_DAY, regularMod;
use Discovery09Adapter;
use NormativeOracle only permutationUnrank1;
use MonsterBootstrap;

var checks = 0;
var failures = 0;

proc check(condition: bool, description: string) {
  checks += 1;
  if condition then
    writeln("ГАРАЗД: ", description);
  else {
    failures += 1;
    writeln("ПОМИЛКА: ", description);
  }
}

proc sameOrder(const ref actual: [1..6] int,
               const ref expected: [1..6] int): bool {
  for position in 1..6 do
    if actual[position] != expected[position] then return false;
  return true;
}

proc isPermutation(const ref order: [1..6] int): bool {
  var seen: [1..6] bool;
  for position in 1..6 {
    const value = order[position];
    if value < 1 || value > 6 then return false;
    if seen[value] then return false;
    seen[value] = true;
  }
  return true;
}

proc calculationForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY;
  if caseNumber == 2 then return FOUNDATION_DAY + 2;
  if caseNumber == 3 then return FOUNDATION_DAY + 12345;
  if caseNumber == 4 then return FOUNDATION_DAY;
  halt("Невідомий тестовий випадок Stage 18.");
  return FOUNDATION_DAY;
}

proc targetForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY + 1;
  if caseNumber == 2 then return FOUNDATION_DAY - 3;
  if caseNumber == 3 then return FOUNDATION_DAY + 67890;
  if caseNumber == 4 then return FOUNDATION_DAY;
  halt("Невідомий тестовий випадок Stage 18.");
  return FOUNDATION_DAY;
}

proc testReverseRankBoundaryControls() {
  const firstInput: bigint = 0;
  const lastInput: bigint = 719;
  const first = legacyReverseLexicographicOrder(firstInput);
  const last = legacyReverseLexicographicOrder(lastInput);
  const canonicalFirst = permutationUnrank1(1);
  const canonicalLast = permutationUnrank1(720);

  check(first.inputRank0 == 0 && first.reverseRank0 == 719 &&
        first.hasOrder && !first.outOfRange && isPermutation(first.order) &&
        sameOrder(first.order, canonicalLast) &&
        !sameOrder(first.order, canonicalFirst),
        "rank0=0 מתהפך ל-rank0=719 ולתמורה הלקסיקוגרפית האחרונה");
  check(last.inputRank0 == 719 && last.reverseRank0 == 0 &&
        last.hasOrder && !last.outOfRange && isPermutation(last.order) &&
        sameOrder(last.order, canonicalFirst) &&
        !sameOrder(last.order, canonicalLast),
        "rank0=719 מתהפך ל-rank0=0 ולתמורה הלקסיקוגרפית הראשונה");

  writeln("STAGE_18_BOUNDARY|0|", first.reverseRank0, "|",
          first.order[1], "|", first.order[2], "|", first.order[3], "|",
          first.order[4], "|", first.order[5], "|", first.order[6]);
  writeln("STAGE_18_BOUNDARY|719|", last.reverseRank0, "|",
          last.order[1], "|", last.order[2], "|", last.order[3], "|",
          last.order[4], "|", last.order[5], "|", last.order[6]);
}

proc testDiscovery09Route() {
  for caseNumber in 1..4 {
    const calculationDay = calculationForCase(caseNumber);
    const targetDay = targetForCase(caseNumber);
    const before = makePatch08Context(calculationDay, targetDay);
    const after = makeDiscovery09Context(calculationDay, targetDay);

    const expectedOneBased = regularMod(after.patch08DropValue - 1, 720) + 1;
    const expectedRank0 = expectedOneBased - 1;
    const expectedReverseRank0: bigint = 719 - expectedRank0;
    const canonicalOrder = permutationUnrank1(expectedOneBased:int);
    const expectedLegacy = legacyReverseLexicographicOrder(expectedRank0);
    const divergent = !sameOrder(after.discovery09Order, canonicalOrder);

    check(before.status == MonsterStatus.patch08Only &&
          before.phase == MonsterPhase.stoppedAtPatch08Boundary &&
          after.status == MonsterStatus.discovery09Only &&
          after.phase == MonsterPhase.stoppedAtDiscovery09Boundary,
          "Discovery09 נכנס דרך Patch08 ועוצר בגבול עצמאי");
    check(after.patch08DropValue == before.patch08DropValue &&
          after.patch08OneBasedOrderNumber == before.patch08OneBasedOrderNumber &&
          after.patch08LegacyRank0 == before.patch08LegacyRank0 &&
          sameOrder(after.patch08Order, before.patch08Order),
          "תוצאת Stage17 הירוקה נשמרת ללא שינוי");
    check(after.discovery09InputRank0 == expectedRank0 &&
          after.discovery09InputRank0 == after.patch08LegacyRank0 &&
          after.discovery09ReverseRank0 == expectedReverseRank0 &&
          after.discovery09ReverseRank0 == 719 - after.discovery09InputRank0,
          "ה-legacy הופך rank0 באמצעות 719-rank0");
    check(after.discovery09HasOrder && !after.discovery09OutOfRange &&
          isPermutation(after.discovery09Order),
          "הסדר ההפוך נשאר תמורה תקינה בתחום");
    check(sameOrder(after.discovery09Order, expectedLegacy.order),
          "המסלול בפועל תואם ל-unrank של ה-rank ההפוך");
    check(divergent,
          "expected-red: הסדר ההפוך שונה מהסדר הלקסיקוגרפי הנורמטיבי");
    check(after.discovery08RawRank0 > 719 &&
          after.discovery08OutOfRange && !after.discovery08HasOrder,
          "צלקת Stage16 נשמרת");
    check(after.patch07VisibleDropHasValue &&
          after.patch07GrindsCompleted == 11 &&
          after.patch07Value == before.patch07Value,
          "תוצאת Stage15 נשמרת");
    check(!after.discovery07VisibleDropHasValue &&
          after.discovery07GrindsCompleted == 10 &&
          after.discovery07MissingGrindIndex == 11 &&
          after.discovery07PartialValue == before.discovery07PartialValue,
          "צלקת Stage14 נשמרת");
    check(after.discovery06ExpectedRedCount == 3 &&
          after.discovery06MatchCount == 0 &&
          after.discovery06MissingSlots[1] == 0 &&
          after.discovery06MissingSlots[2] == -2 &&
          after.discovery06MissingSlots[3] == -6,
          "צלקת Stage12 נשמרת");
    check(after.patch06HiddenMappingCount == before.patch06HiddenMappingCount &&
          after.patch06PositiveReadCount == before.patch06PositiveReadCount &&
          after.legacyPriorInvocationCount == before.legacyPriorInvocationCount,
          "מיפוי Stage13 וקריאות LegacyPrior נשמרים");
    check(before.branchTrace.size == 17 &&
          after.branchTrace.size == 18 &&
          after.branchTrace[17] == "DISCOVERY_09_REVERSE_LEXICOGRAPHIC_RANK",
          "נוספה רק נקודת trace אחת עבור Discovery09");
    check(before.metrics.size == 24 &&
          after.metrics.size == before.metrics.size + 2 &&
          after.metrics.get("discovery09.calls", 0) == 1 &&
          after.metrics.get("legacyReverseLexicographicOrder.calls", 0) == 1,
          "נוספו רק שתי מדידות Discovery09");

    var hasOrderFlag = 0;
    var outOfRangeFlag = 0;
    var divergentFlag = 0;
    if after.discovery09HasOrder then hasOrderFlag = 1;
    if after.discovery09OutOfRange then outOfRangeFlag = 1;
    if divergent then divergentFlag = 1;
    writeln("STAGE_18_DROP|", caseNumber, "|", after.patch08DropValue);
    writeln("STAGE_18_ONE_BASED|", caseNumber, "|", after.patch08OneBasedOrderNumber);
    writeln("STAGE_18_INPUT_RANK0|", caseNumber, "|", after.discovery09InputRank0);
    writeln("STAGE_18_REVERSE_RANK0|", caseNumber, "|", after.discovery09ReverseRank0);
    writeln("STAGE_18_ORDER|", caseNumber, "|",
            after.discovery09Order[1], "|", after.discovery09Order[2], "|",
            after.discovery09Order[3], "|", after.discovery09Order[4], "|",
            after.discovery09Order[5], "|", after.discovery09Order[6]);
    writeln("STAGE_18_RESULT|", caseNumber, "|",
            hasOrderFlag, "|", outOfRangeFlag, "|", divergentFlag);
  }
}

proc main() {
  writeln("Stage 18 DISCOVERY09: reverse-lexicographic rank interpretation");
  testReverseRankBoundaryControls();
  testDiscovery09Route();

  if failures != 0 then
    halt("STAGE_18_DISCOVERY09_FAILED: кількість помилок=" + failures:string);

  writeln("STAGE_18_CHECKS=", checks);
  writeln("STAGE_18_DISCOVERY09_EXPECTED_RED=CONFIRMED");
  halt("DISCOVERY09_EXPECTED_RED: reverse-rank legacy interpretation diverges from canonical order");
}
