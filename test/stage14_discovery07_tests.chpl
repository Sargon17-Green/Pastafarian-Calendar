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
  halt("Невідомий тестовий випадок Stage 14.");
  return FOUNDATION_DAY;
}

proc targetForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY + 1;
  if caseNumber == 2 then return FOUNDATION_DAY - 3;
  if caseNumber == 3 then return FOUNDATION_DAY + 67890;
  if caseNumber == 4 then return FOUNDATION_DAY;
  halt("Невідомий тестовий випадок Stage 14.");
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

proc testDiscovery07ProductionRoute() {
  const referenceStones = buildStones();

  for caseNumber in 1..4 {
    const calculationDay = calculationForCase(caseNumber);
    const targetDay = targetForCase(caseNumber);
    const before = makePatch06Context(calculationDay, targetDay);
    const after = makeDiscovery07Context(calculationDay, targetDay);
    const expectedCounts = workCounts(calculationDay, targetDay);
    const expectedHidden = buildHiddenDrops(expectedCounts, referenceStones);
    const expectedVisible = buildVisibleDrops(expectedCounts,
                                               referenceStones,
                                               expectedHidden);

    check(before.status == MonsterStatus.patch06Only &&
          after.status == MonsterStatus.discovery07Only &&
          after.phase == MonsterPhase.stoppedAtDiscovery07Boundary,
          "Discovery07 נכנס דרך Patch06 ועוצר בגבול עצמאי");
    check(sameCounts(after.discovery05Counts, expectedCounts),
          "Discovery07 שומר את WorkCounts הקודמים");
    check(after.discovery07InputIndex == 1 &&
          !after.discovery07VisibleDropHasValue &&
          after.discovery07GrindsCompleted == 10 &&
          after.discovery07MissingGrindIndex == 11,
          "האינדוקס ההיסטורי משלים עשר טחינות וחסר באינדקס 11");
    check(after.discovery07PartialValue ==
          after.discovery07GrindValues[10] &&
          after.discovery07PartialValue != expectedVisible[1],
          "הפלט החלקי שונה מהטיפה הנורמטיבית המלאה");
    check(after.discovery06ExpectedRedCount == 3 &&
          after.discovery06MatchCount == 0 &&
          after.discovery06MissingSlots[1] == 0 &&
          after.discovery06MissingSlots[2] == -2 &&
          after.discovery06MissingSlots[3] == -6,
          "צלקת Stage12 נשמרת ללא hidden fallback חדש");
    check(after.patch06HiddenMappingCount == before.patch06HiddenMappingCount &&
          after.patch06PositiveReadCount == before.patch06PositiveReadCount &&
          after.legacyPriorInvocationCount == before.legacyPriorInvocationCount,
          "תוצאות Patch06 ומספר קריאות LegacyPrior נשמרים");
    check(before.branchTrace.size == 13 &&
          after.branchTrace.size == 14 &&
          after.branchTrace[13] == "DISCOVERY_07_LEGACY_GRIND_INDEXING",
          "נוספה רק נקודת trace אחת עבור Discovery07");
    check(before.metrics.size == 16 &&
          after.metrics.size == 18 &&
          after.metrics.get("discovery07.calls", 0) == 1 &&
          after.metrics.get("legacyVisibleDrop.calls", 0) == 1,
          "נוספו רק שתי מדידות Discovery07");

    writeln("STAGE_14_BASE|", caseNumber, "|", after.discovery07BaseValue);
    for grind in 1..10 {
      check(after.discovery07GrindValues[grind] != 0,
            "ערך ביניים של טחינה נשמר");
      writeln("STAGE_14_LEGACY_GRIND|", caseNumber, "|",
              grind, "|", after.discovery07GrindValues[grind]);
    }
    writeln("STAGE_14_RESULT|", caseNumber, "|",
            after.discovery07GrindsCompleted, "|",
            after.discovery07MissingGrindIndex, "|",
            after.discovery07PartialValue, "|", expectedVisible[1]);
  }
}

proc main() {
  writeln("Stage 14 DISCOVERY07: legacy visible-grind table indexing");
  testDiscovery07ProductionRoute();

  if failures != 0 then
    halt("STAGE_14_DISCOVERY07_FAILED: кількість помилок=" + failures:string);

  writeln("STAGE_14_CHECKS=", checks);
  writeln("STAGE_14_DISCOVERY07_EXPECTED_RED=CONFIRMED");
  halt("DISCOVERY07_EXPECTED_RED: legacy grind index 11 is absent without index-0 sentinel");
}
