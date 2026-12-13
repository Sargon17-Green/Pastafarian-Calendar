use BigInteger;
use ExactMath only FOUNDATION_DAY;
use LegacyStoneMutation only StoneState;
use LegacyHiddenDrops only HiddenWorkCounts, hiddenByNearness;
use Patch05Adapter;
use MonsterBootstrap;
use NormativeOracle only WorkCounts, buildStones, buildHiddenDrops, workCounts;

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
  halt("Невідомий тестовий випадок Stage 11.");
  return FOUNDATION_DAY;
}

proc targetForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY + 1;
  if caseNumber == 2 then return FOUNDATION_DAY - 3;
  if caseNumber == 3 then return FOUNDATION_DAY + 67890;
  if caseNumber == 4 then return FOUNDATION_DAY;
  halt("Невідомий тестовий випадок Stage 11.");
  return FOUNDATION_DAY;
}

proc testCoefficientTranslator() {
  const expectedA: [1..7] int = [3, 5, 7, 9, 11, 13, 15];
  const expectedB: [1..7] int = [4, 7, 10, 13, 16, 19, 22];
  const expectedC: [1..7] int = [6, 10, 14, 18, 22, 26, 30];
  const expectedD: [1..7] int = [8, 12, 16, 20, 24, 28, 32];

  for k in 1..7 {
    const actual = coeffForHidden(k);
    check(actual.a == expectedA[k] &&
          actual.b == expectedB[k] &&
          actual.c == expectedC[k] &&
          actual.d == expectedD[k],
          "coeffForHidden переводить номер k з відліком від найближчої краплі в індекс 8-k");
  }
}

proc testRouteIsolation() {
  const calculationDay = FOUNDATION_DAY;
  const targetDay = FOUNDATION_DAY + 1;
  const before = makeDiscovery05Context(calculationDay, targetDay);
  const after = makePatch05Context(calculationDay, targetDay);
  const expectedCounts = workCounts(calculationDay, targetDay);

  check(before.status == MonsterStatus.discovery05Only &&
        before.phase == MonsterPhase.stoppedAtDiscovery05Boundary,
        "Stage 10 залишається окремою межею Discovery 05");
  check(after.status == MonsterStatus.patch05Only &&
        after.phase == MonsterPhase.stoppedAtPatch05Boundary,
        "Stage 11 завершується на власній межі Patch 05");
  check(sameCounts(after.discovery05Counts, expectedCounts),
        "WorkCounts попередніх етапів не змінено");

  check(after.branchTrace.size == before.branchTrace.size + 1 &&
        before.branchTrace.size == 10 &&
        after.branchTrace.size == 11 &&
        after.branchTrace[10] == "PATCH_05_HIDDEN_COEFFICIENT_INDEX_TRANSLATION",
        "додано лише одну подію трасування Stage 11");
  if before.branchTrace.size == 10 && after.branchTrace.size == 11 {
    for i in 0..9 do
      check(after.branchTrace[i] == before.branchTrace[i],
            "історичний префікс трасування збережено");
  }

  check(before.metrics.size == 10 && after.metrics.size == 11 &&
        after.metrics.get("patch05.calls", 0) == 1,
        "Stage 11 додає лише власну спостережну метрику");
  for key in ["bootstrap.calls", "discovery01.calls", "patch01.calls",
              "discovery02.calls", "patch02.calls", "discovery03.calls",
              "patch03.calls", "discovery04.calls", "patch04.calls",
              "discovery05.calls"] {
    check(before.metrics.get(key, 0) == 1 &&
          after.metrics.get(key, 0) == 1,
          "попередню метрику збережено");
  }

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

  for k in 1..7 do
    check(hiddenByNearness(after.discovery05HiddenStorage, k) ==
          hiddenByNearness(before.discovery05HiddenStorage, k),
          "очікуваний дефект Stage 10 збережено");
}

proc testPatch05Differential() {
  const referenceStones = buildStones();

  for caseNumber in 1..4 {
    const calculationDay = calculationForCase(caseNumber);
    const targetDay = targetForCase(caseNumber);
    const context = makePatch05Context(calculationDay, targetDay);
    const expectedCounts = workCounts(calculationDay, targetDay);
    const expectedHidden = buildHiddenDrops(expectedCounts, referenceStones);

    check(sameCounts(context.discovery05Counts, expectedCounts),
          "WorkCounts збігаються з незалежним нормативним маршрутом для тестів");
    writeln("STAGE_11_CASE_INPUT|", caseNumber, "|",
            calculationDay, "|", targetDay);

    var patchedMatches = 0;
    var legacyDivergent = 0;
    var legacyControls = 0;
    for k in 1..7 {
      const patched = hiddenByNearness(context.patch05HiddenStorage, k);
      const legacy = hiddenByNearness(context.discovery05HiddenStorage, k);
      if patched == expectedHidden[k] then patchedMatches += 1;
      if legacy != expectedHidden[k] then legacyDivergent += 1;
      else legacyControls += 1;
      writeln("STAGE_11_PATCHED|", caseNumber, "|", k, "|", patched);
      writeln("STAGE_11_LEGACY|", caseNumber, "|", k, "|", legacy);
    }

    check(patchedMatches == 7 &&
          legacyDivergent == 6 &&
          legacyControls == 1,
          "Patch 05 виправляє 7/7 значень і зберігає 6/7 історичних розбіжностей та контрольний збіг");
    writeln("STAGE_11_COUNTS|", caseNumber, "|",
            patchedMatches, "|", legacyDivergent, "|", legacyControls);
  }
}

proc main() {
  writeln("Stage 11 PATCH05 — перетворення індексів ближніх і дальніх коефіцієнтів");
  testCoefficientTranslator();
  testRouteIsolation();
  testPatch05Differential();

  if failures != 0 then
    halt("STAGE_11_PATCH_05_FAILED: кількість помилок=" + failures:string);

  writeln("STAGE_11_CHECKS=", checks);
  writeln("STAGE_11_PATCH_05_RESULT=PASS");
}
