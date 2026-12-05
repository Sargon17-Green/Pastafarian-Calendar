use BigInteger;
use ExactMath only FOUNDATION_DAY;
use LegacyHiddenDrops only HiddenWorkCounts;
use NormativeOracle only WorkCounts, buildStones, buildHiddenDrops,
                       buildVisibleDrops, workCounts;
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

proc calculationForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY;
  if caseNumber == 2 then return FOUNDATION_DAY + 2;
  if caseNumber == 3 then return FOUNDATION_DAY + 12345;
  if caseNumber == 4 then return FOUNDATION_DAY;
  halt("Невідомий тестовий випадок Stage 15.");
  return FOUNDATION_DAY;
}

proc targetForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY + 1;
  if caseNumber == 2 then return FOUNDATION_DAY - 3;
  if caseNumber == 3 then return FOUNDATION_DAY + 67890;
  if caseNumber == 4 then return FOUNDATION_DAY;
  halt("Невідомий тестовий випадок Stage 15.");
  return FOUNDATION_DAY;
}

proc sameCounts(const ref actual: HiddenWorkCounts,
                const ref expected: WorkCounts): bool {
  return actual.action == expected.action &&
         actual.target == expected.target &&
         actual.distance == expected.distance &&
         actual.connection == expected.connection &&
         actual.direction == expected.direction;
}

proc testPatch07ProductionRoute() {
  const referenceStones = buildStones();

  for caseNumber in 1..4 {
    const calculationDay = calculationForCase(caseNumber);
    const targetDay = targetForCase(caseNumber);
    const before = makeDiscovery07Context(calculationDay, targetDay);
    const after = makePatch07Context(calculationDay, targetDay);
    const expectedCounts = workCounts(calculationDay, targetDay);
    const expectedHidden = buildHiddenDrops(expectedCounts, referenceStones);
    const expectedVisible = buildVisibleDrops(expectedCounts,
                                               referenceStones,
                                               expectedHidden);

    check(before.status == MonsterStatus.discovery07Only &&
          after.status == MonsterStatus.patch07Only &&
          after.phase == MonsterPhase.stoppedAtPatch07Boundary,
          "Patch07 נכנס דרך Discovery07 ועוצר בגבול עצמאי");
    check(sameCounts(after.discovery05Counts, expectedCounts),
          "Patch07 שומר את WorkCounts הקודמים");
    check(after.patch07InputIndex == 1 &&
          after.patch07VisibleDropHasValue &&
          after.patch07GrindsCompleted == 11,
          "שורת sentinel מאפשרת את כל אחת עשרה הטחינות");
    check(after.patch07BaseValue == after.discovery07BaseValue,
          "Patch07 משנה רק את מיפוי הטבלה ולא את ערך הבסיס");
    check(after.patch07Value == expectedVisible[1] &&
          after.patch07GrindValues[11] == after.patch07Value,
          "הטיפה המתוקנת תואמת את ה-oracle הנורמטיבי");
    check(!after.discovery07VisibleDropHasValue &&
          after.discovery07GrindsCompleted == 10 &&
          after.discovery07MissingGrindIndex == 11 &&
          after.discovery07PartialValue == before.discovery07PartialValue,
          "ראיית expected-red של Stage14 נשמרת ללא שינוי");
    check(after.discovery06ExpectedRedCount == 3 &&
          after.discovery06MatchCount == 0 &&
          after.discovery06MissingSlots[1] == 0 &&
          after.discovery06MissingSlots[2] == -2 &&
          after.discovery06MissingSlots[3] == -6,
          "צלקת Stage12 נשמרת");
    check(after.patch06HiddenMappingCount == before.patch06HiddenMappingCount &&
          after.patch06PositiveReadCount == before.patch06PositiveReadCount &&
          after.legacyPriorInvocationCount == before.legacyPriorInvocationCount,
          "תוצאות Patch06 וקריאות LegacyPrior נשמרות");
    check(before.branchTrace.size == 14 &&
          after.branchTrace.size == 15 &&
          after.branchTrace[14] == "PATCH_07_SENTINEL_GRIND_TABLE",
          "נוספה רק נקודת trace אחת עבור Patch07");
    check(before.metrics.size == 18 &&
          after.metrics.size == 20 &&
          after.metrics.get("patch07.calls", 0) == 1 &&
          after.metrics.get("patch07VisibleDrop.calls", 0) == 1,
          "נוספו רק שתי מדידות Patch07");

    writeln("STAGE_15_BASE|", caseNumber, "|", after.patch07BaseValue);
    for grind in 1..11 {
      check(after.patch07GrindValues[grind] != 0,
            "ערך ביניים של טחינה נשמר");
      writeln("STAGE_15_PATCHED_GRIND|", caseNumber, "|",
              grind, "|", after.patch07GrindValues[grind]);
    }
    writeln("STAGE_15_RESULT|", caseNumber, "|",
            after.patch07GrindsCompleted, "|",
            after.patch07Value, "|", expectedVisible[1]);
  }
}

proc main() {
  writeln("Stage 15 PATCH07: sentinel row at grind index zero");
  testPatch07ProductionRoute();

  if failures != 0 then
    halt("STAGE_15_PATCH07_FAILED: кількість помилок=" + failures:string);

  writeln("STAGE_15_CHECKS=", checks);
  writeln("STAGE_15_PATCH07_GREEN=PASS");
}
