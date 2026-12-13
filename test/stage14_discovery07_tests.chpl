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
          "Discovery07 починається з Patch06 і зупиняється на власній межі");
    check(sameCounts(after.discovery05Counts, expectedCounts),
          "Discovery07 зберігає попередні WorkCounts");
    check(after.discovery07InputIndex == 1 &&
          !after.discovery07VisibleDropHasValue &&
          after.discovery07GrindsCompleted == 10 &&
          after.discovery07MissingGrindIndex == 11,
          "Історична індексація забезпечує десять помелів, а індекс 11 відсутній");
    check(after.discovery07PartialValue ==
          after.discovery07GrindValues[10] &&
          after.discovery07PartialValue != expectedVisible[1],
          "Частковий результат відрізняється від повної нормативної краплі");
    check(after.discovery06ExpectedRedCount == 3 &&
          after.discovery06MatchCount == 0 &&
          after.discovery06MissingSlots[1] == 0 &&
          after.discovery06MissingSlots[2] == -2 &&
          after.discovery06MissingSlots[3] == -6,
          "Збережено слід дефекту Stage12 без нової підстановки прихованих крапель");
    check(after.patch06HiddenMappingCount == before.patch06HiddenMappingCount &&
          after.patch06PositiveReadCount == before.patch06PositiveReadCount &&
          after.legacyPriorInvocationCount == before.legacyPriorInvocationCount,
          "Збережено результати Patch06 і кількість викликів LegacyPrior");
    check(before.branchTrace.size == 13 &&
          after.branchTrace.size == 14 &&
          after.branchTrace[13] == "DISCOVERY_07_LEGACY_GRIND_INDEXING",
          "Для Discovery07 додано лише одну точку трасування");
    check(before.metrics.size == 16 &&
          after.metrics.size == 18 &&
          after.metrics.get("discovery07.calls", 0) == 1 &&
          after.metrics.get("legacyVisibleDrop.calls", 0) == 1,
          "Додано лише два вимірювання Discovery07");

    writeln("STAGE_14_BASE|", caseNumber, "|", after.discovery07BaseValue);
    for grind in 1..10 {
      check(after.discovery07GrindValues[grind] != 0,
            "Проміжне значення помелу збережено");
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
  writeln("Stage 14 DISCOVERY07 — історична індексація таблиці помелів видимої краплі");
  testDiscovery07ProductionRoute();

  if failures != 0 then
    halt("STAGE_14_DISCOVERY07_FAILED: кількість помилок=" + failures:string);

  writeln("STAGE_14_CHECKS=", checks);
  writeln("STAGE_14_DISCOVERY07_EXPECTED_RED=CONFIRMED");
  halt("DISCOVERY07_EXPECTED_RED: в історичній таблиці без службового рядка з індексом 0 немає індексу помелу 11");
}
