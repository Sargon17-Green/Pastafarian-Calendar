use BigInteger;
use ExactMath only FOUNDATION_DAY;
use LegacyStoneMutation only StoneState;
use MonsterBootstrap;
use NormativeOracle only buildStones, Stone;
use Patch04Adapter only stonePatch;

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

proc fromReference(const ref stone: Stone): StoneState {
  return new StoneState(stone.wheat, stone.barley, stone.salt,
                        stone.bitter, stone.red);
}

proc differingFields(const ref actual: StoneState,
                     const ref expected: StoneState): int {
  var count = 0;
  if actual.wheat != expected.wheat then count += 1;
  if actual.barley != expected.barley then count += 1;
  if actual.salt != expected.salt then count += 1;
  if actual.bitter != expected.bitter then count += 1;
  if actual.red != expected.red then count += 1;
  return count;
}

proc seedStone(): StoneState {
  return new StoneState(new bigint(17), new bigint(29), new bigint(43),
                        new bigint(71), new bigint(101));
}

proc testFirstTransition() {
  const seed = seedStone();
  const reference = buildStones();
  const expected = fromReference(reference[2]);
  const actual = stonePatch(2, seed);

  check(sameState(seed, seedStone()),
        "stonePatch не змінює вхідний знімок");
  check(sameState(actual, expected),
        "Перший виправлений перехід збігається з тестовим нормативним еталоном");
  check(actual.wheat == 378 && actual.barley == 1073 &&
        actual.salt == 2375 && actual.bitter == 6195 &&
        actual.red == 10493,
        "Перший виправлений рядок має п’ять канонічних значень");
}

proc testRouteIsolation() {
  const f = FOUNDATION_DAY;
  const before = makeDiscovery04Context(f, f + 1);
  const after = makePatch04Context(f, f + 1);

  check(before.status == MonsterStatus.discovery04Only &&
        before.phase == MonsterPhase.stoppedAtDiscovery04Boundary,
        "Попередній Stage 8 залишається окремим історичним маршрутом");
  check(after.status == MonsterStatus.patch04Only &&
        after.phase == MonsterPhase.stoppedAtPatch04Boundary,
        "Stage 9 завершується на власній межі Patch 04");
  check(after.discovery01Input == before.discovery01Input &&
        after.discovery01LegacyOutput == before.discovery01LegacyOutput &&
        after.patch01CorrectedOutput == before.patch01CorrectedOutput &&
        after.discovery02Input == before.discovery02Input &&
        after.discovery02LegacyOutput == before.discovery02LegacyOutput &&
        after.patch02CorrectedOutput == before.patch02CorrectedOutput &&
        after.discovery03LegacyOutput == before.discovery03LegacyOutput &&
        after.patch03CorrectedOutput == before.patch03CorrectedOutput,
        "попередні результати Stage 1–7 збережено");
  check(before.branchTrace.size == 8 && after.branchTrace.size == 9 &&
        after.branchTrace[8] == "PATCH_04_SNAPSHOT_STONE_MUTATION",
        "Patch 04 додає лише одну нову подію трасування");
  if before.branchTrace.size == 8 && after.branchTrace.size == 9 {
    for i in 0..7 do
      check(after.branchTrace[i] == before.branchTrace[i],
            "історичний префікс трасування не змінено");
  }
  check(before.metrics.size == 8 && after.metrics.size == 9 &&
        after.metrics.get("patch04.calls", 0) == 1,
        "додано лише окрему спостережну метрику Patch 04");
  for key in ["bootstrap.calls", "discovery01.calls", "patch01.calls",
              "discovery02.calls", "patch02.calls", "discovery03.calls",
              "patch03.calls", "discovery04.calls"] do
    check(before.metrics.get(key, 0) == 1 &&
          after.metrics.get(key, 0) == 1,
          "попередня метрика залишається незмінною");
  for i in 1..46 do
    check(sameState(before.discovery04StoneTable[i],
                    after.discovery04StoneTable[i]),
          "Історичний рядок Stage 8 збережено окремо");
}

proc testFullTableDifferential() {
  const f = FOUNDATION_DAY;
  const legacy = makeDiscovery04Context(f, f + 1);
  const patched = makePatch04Context(f, f + 1);
  const reference = buildStones();

  var rows = 0;
  var patchedDivergentRows = 0;
  var patchedDivergentFields = 0;
  var legacyDivergentRows = 0;
  var legacyDivergentFields = 0;
  var row2LegacyDivergentFields = 0;

  for i in 1..46 {
    const actual = patched.patch04StoneTable[i];
    const old = legacy.discovery04StoneTable[i];
    const expected = fromReference(reference[i]);
    const patchMismatches = differingFields(actual, expected);
    const oldMismatches = differingFields(old, expected);

    if patchMismatches > 0 then patchedDivergentRows += 1;
    if oldMismatches > 0 then legacyDivergentRows += 1;
    patchedDivergentFields += patchMismatches;
    legacyDivergentFields += oldMismatches;
    if i == 2 then row2LegacyDivergentFields = oldMismatches;

    writeln("PATCH04_ROW|", i, "|", actual.wheat, "|", actual.barley,
            "|", actual.salt, "|", actual.bitter, "|", actual.red);
    if i == 2 then
      writeln("STAGE08_ROW2|2|", old.wheat, "|", old.barley, "|",
              old.salt, "|", old.bitter, "|", old.red);
    rows += 1;
  }

  check(rows == 46 && patchedDivergentRows == 0 &&
        patchedDivergentFields == 0,
        "усі 46 рядків і 230 полів Patch 04 збігаються з NormativeOracle");
  check(legacyDivergentRows == 45 && legacyDivergentFields == 224 &&
        row2LegacyDivergentFields == 4,
        "Збережено слід історичного дефекту Stage 8 у 45 рядках і 224 полях, у рядку 2 розходяться 4/5 полів");

  writeln("STAGE_09_DIFFERENTIAL|rows=", rows,
          "|fields=", rows * 5,
          "|divergent_rows=", patchedDivergentRows,
          "|divergent_fields=", patchedDivergentFields);
  writeln("STAGE_09_STAGE08_SCAR|divergent_rows=", legacyDivergentRows,
          "|divergent_fields=", legacyDivergentFields,
          "|row2=", row2LegacyDivergentFields, "/5");
}

proc main() {
  writeln("Stage 9 PATCH04 — виправлення історичної зміни каменів за допомогою знімка");
  testFirstTransition();
  testRouteIsolation();
  testFullTableDifferential();

  if failures != 0 then
    halt("STAGE_09_PATCH_04_FAILED: кількість порушень інваріантів=" + failures:string);

  writeln("STAGE_09_CHECKS=", checks);
  writeln("STAGE_09_PATCH_04_RESULT=PASS");
}
