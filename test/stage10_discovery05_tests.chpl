use BigInteger;
use ExactMath only FOUNDATION_DAY;
use LegacyStoneMutation only StoneState;
use LegacyHiddenDrops;
use MonsterBootstrap;
use NormativeOracle only WorkCounts, buildStones, buildHiddenDrops, workCounts, Stone;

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

proc sameState(const ref left: StoneState,
               const ref right: StoneState): bool {
  return left.wheat == right.wheat &&
         left.barley == right.barley &&
         left.salt == right.salt &&
         left.bitter == right.bitter &&
         left.red == right.red;
}

proc sameCounts(const ref actual: HiddenWorkCounts,
                const ref expected: WorkCounts): bool {
  return actual.action == expected.action &&
         actual.target == expected.target &&
         actual.distance == expected.distance &&
         actual.connection == expected.connection &&
         actual.direction == expected.direction;
}

proc calculationForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY;
  if caseNumber == 2 then return FOUNDATION_DAY + 2;
  if caseNumber == 3 then return FOUNDATION_DAY + 12345;
  if caseNumber == 4 then return FOUNDATION_DAY;
  halt("Невідомий тестовий випадок Stage 10.");
  return FOUNDATION_DAY;
}

proc targetForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY + 1;
  if caseNumber == 2 then return FOUNDATION_DAY - 3;
  if caseNumber == 3 then return FOUNDATION_DAY + 67890;
  if caseNumber == 4 then return FOUNDATION_DAY;
  halt("Невідомий тестовий випадок Stage 10.");
  return FOUNDATION_DAY;
}

proc testRouteIsolation() {
  const calculationDay = FOUNDATION_DAY;
  const targetDay = FOUNDATION_DAY + 1;
  const before = makePatch04Context(calculationDay, targetDay);
  const after = makeDiscovery05Context(calculationDay, targetDay);
  const expectedCounts = workCounts(calculationDay, targetDay);

  check(before.status == MonsterStatus.patch04Only &&
        before.phase == MonsterPhase.stoppedAtPatch04Boundary,
        "попередній Stage 9 Patch 04 залишається окремою межею");
  check(after.status == MonsterStatus.discovery05Only &&
        after.phase == MonsterPhase.stoppedAtDiscovery05Boundary,
        "Stage 10 завершується на власній межі Discovery 05");
  check(sameCounts(after.discovery05Counts, expectedCounts),
        "п'ять лічильників походять із прийнятих маршрутів Stage 6–9");

  check(after.branchTrace.size == before.branchTrace.size + 1 &&
        after.branchTrace.size == 10 &&
        after.branchTrace[9] == "DISCOVERY_05_REVERSED_HIDDEN_COEFFICIENTS",
        "додано лише одну подію трасування Stage 10");
  if before.branchTrace.size == 9 && after.branchTrace.size == 10 {
    for i in 0..8 do
      check(after.branchTrace[i] == before.branchTrace[i],
            "історичний префікс трасування не змінено");
  }

  check(before.metrics.size == 9 && after.metrics.size == 10 &&
        after.metrics.get("discovery05.calls", 0) == 1,
        "Stage 10 додає лише власну спостережну метрику");
  for key in ["bootstrap.calls", "discovery01.calls", "patch01.calls",
              "discovery02.calls", "patch02.calls", "discovery03.calls",
              "patch03.calls", "discovery04.calls", "patch04.calls"] do
    check(before.metrics.get(key, 0) == 1 &&
          after.metrics.get(key, 0) == 1,
          "попередню метрику збережено");

  check(after.discovery01Input == before.discovery01Input &&
        after.discovery01LegacyOutput == before.discovery01LegacyOutput &&
        after.patch01CorrectedOutput == before.patch01CorrectedOutput &&
        after.discovery02Input == before.discovery02Input &&
        after.discovery02LegacyOutput == before.discovery02LegacyOutput &&
        after.patch02CorrectedOutput == before.patch02CorrectedOutput &&
        after.discovery03LegacyOutput == before.discovery03LegacyOutput &&
        after.patch03CorrectedOutput == before.patch03CorrectedOutput,
        "результати Stage 1–7 не змінено");

  for i in 1..46 {
    check(sameState(after.discovery04StoneTable[i],
                    before.discovery04StoneTable[i]),
          "історичну таблицю Stage 8 збережено");
    check(sameState(after.patch04StoneTable[i],
                    before.patch04StoneTable[i]),
          "виправлену таблицю Stage 9 збережено");
  }
}

proc testHiddenDropExpectedRed() {
  const referenceStones = buildStones();

  for caseIndex in 1..4 {
    const calculationDay = calculationForCase(caseIndex);
    const targetDay = targetForCase(caseIndex);
    const actualContext = makeDiscovery05Context(calculationDay, targetDay);
    const expectedCounts = workCounts(calculationDay, targetDay);
    const expectedHidden = buildHiddenDrops(expectedCounts, referenceStones);

    check(sameCounts(actualContext.discovery05Counts, expectedCounts),
          "WorkCounts збігаються з незалежним нормативним маршрутом для тестів");

    writeln("STAGE_10_CASE_INPUT|", caseIndex, "|",
            calculationDay, "|", targetDay);

    var divergent = 0;
    var controls = 0;
    for k in 1..7 {
      const actual = hiddenByNearness(actualContext.discovery05HiddenStorage, k);
      if actual != expectedHidden[k] then divergent += 1;
      else controls += 1;
      writeln("STAGE_10_HIDDEN|", caseIndex, "|", k, "|", actual);
    }

    check(divergent == 6 && controls == 1 &&
          hiddenByNearness(actualContext.discovery05HiddenStorage, 4) ==
            expectedHidden[4],
          "Шість із семи коефіцієнтів дають розбіжність, середній слугує для контролю");
    writeln("STAGE_10_COUNTS|", caseIndex, "|",
            divergent, "|", controls);
  }
}

proc main() {
  writeln("Stage 10 DISCOVERY05: зворотний порядок коефіцієнтів прихованих крапель");
  testRouteIsolation();
  testHiddenDropExpectedRed();

  if failures != 0 then
    halt("STAGE_10_DISCOVERY_05_FAILED: кількість помилок=" + failures:string);

  writeln("STAGE_10_CHECKS=", checks);
  writeln("STAGE_10_DISCOVERY_05_EXPECTED_RED=CONFIRMED");
  halt("DISCOVERY05_EXPECTED_RED: зворотну таблицю коефіцієнтів прочитано без перетворення ближніх і дальніх індексів");
}
