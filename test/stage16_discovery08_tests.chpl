use BigInteger;
use ExactMath only FOUNDATION_DAY;
use LegacyPermutationOrder;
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

proc calculationForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY;
  if caseNumber == 2 then return FOUNDATION_DAY + 2;
  if caseNumber == 3 then return FOUNDATION_DAY + 12345;
  if caseNumber == 4 then return FOUNDATION_DAY;
  halt("Невідомий тестовий випадок Stage 16.");
  return FOUNDATION_DAY;
}

proc targetForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY + 1;
  if caseNumber == 2 then return FOUNDATION_DAY - 3;
  if caseNumber == 3 then return FOUNDATION_DAY + 67890;
  if caseNumber == 4 then return FOUNDATION_DAY;
  halt("Невідомий тестовий випадок Stage 16.");
  return FOUNDATION_DAY;
}

proc testLegacyUnrankValidDomain() {
  const zeroRank: bigint = 0;
  const lastRank: bigint = 719;
  const first = oldPermutationUnrank0(zeroRank);
  const last = oldPermutationUnrank0(lastRank);
  const normativeFirst = permutationUnrank1(1);
  const normativeLast = permutationUnrank1(720);

  check(first.hasOrder && !first.outOfRange &&
        sameOrder(first.order, normativeFirst),
        "rank0=0 תואם לתמורה הלקסיקוגרפית הראשונה");
  check(last.hasOrder && !last.outOfRange &&
        sameOrder(last.order, normativeLast),
        "rank0=719 תואם לתמורה הלקסיקוגרפית האחרונה");
}

proc testDiscovery08RawRankRoute() {
  for caseNumber in 1..4 {
    const calculationDay = calculationForCase(caseNumber);
    const targetDay = targetForCase(caseNumber);
    const before = makePatch07Context(calculationDay, targetDay);
    const after = makeDiscovery08Context(calculationDay, targetDay);

    check(before.status == MonsterStatus.patch07Only &&
          after.status == MonsterStatus.discovery08Only &&
          after.phase == MonsterPhase.stoppedAtDiscovery08Boundary,
          "Discovery08 נכנס דרך Patch07 ועוצר בגבול עצמאי");
    check(after.discovery08DropValue == before.patch07Value &&
          after.discovery08RawRank0 == after.discovery08DropValue - 1,
          "הקריאה ההיסטורית מעבירה dropValue-1 ללא נרמול");
    check(after.discovery08RawRank0 > 719 &&
          after.discovery08OutOfRange &&
          !after.discovery08HasOrder,
          "ה-rank הגולמי מחוץ לתחום 0..719 ואין סדר קערות");
    check(after.patch07VisibleDropHasValue &&
          after.patch07GrindsCompleted == 11 &&
          after.patch07Value == before.patch07Value,
          "תוצאת Stage15 הירוקה נשמרת ללא שינוי");
    check(!after.discovery07VisibleDropHasValue &&
          after.discovery07GrindsCompleted == 10 &&
          after.discovery07MissingGrindIndex == 11 &&
          after.discovery07PartialValue == before.discovery07PartialValue,
          "ראיית expected-red של Stage14 נשמרת");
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
    check(before.branchTrace.size == 15 &&
          after.branchTrace.size == 16 &&
          after.branchTrace[15] == "DISCOVERY_08_RAW_DROP_MINUS_ONE_RANK",
          "נוספה רק נקודת trace אחת עבור Discovery08");
    check(before.metrics.size == 20 &&
          after.metrics.size == 22 &&
          after.metrics.get("discovery08.calls", 0) == 1 &&
          after.metrics.get("legacyPermutationUnrank0.calls", 0) == 1,
          "נוספו רק שתי מדידות Discovery08");

    var outOfRangeFlag = 0;
    var hasOrderFlag = 0;
    if after.discovery08OutOfRange then outOfRangeFlag = 1;
    if after.discovery08HasOrder then hasOrderFlag = 1;
    writeln("STAGE_16_DROP|", caseNumber, "|", after.discovery08DropValue);
    writeln("STAGE_16_RAW_RANK0|", caseNumber, "|", after.discovery08RawRank0);
    writeln("STAGE_16_RESULT|", caseNumber, "|", outOfRangeFlag, "|", hasOrderFlag);
  }
}

proc main() {
  writeln("Stage 16 DISCOVERY08: raw drop-1 sent to zero-based permutation unranker");
  testLegacyUnrankValidDomain();
  testDiscovery08RawRankRoute();

  if failures != 0 then
    halt("STAGE_16_DISCOVERY08_FAILED: кількість помилок=" + failures:string);

  writeln("STAGE_16_CHECKS=", checks);
  writeln("STAGE_16_DISCOVERY08_EXPECTED_RED=CONFIRMED");
  halt("DISCOVERY08_EXPECTED_RED: raw drop-1 rank is outside 0..719");
}
