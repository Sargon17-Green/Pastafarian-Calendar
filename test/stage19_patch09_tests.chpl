use BigInteger;
use ExactMath only FOUNDATION_DAY, save, square;
use NormativeOracle only permutationUnrank1, initialBowls, workCounts, buildStones;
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

proc sameBigintArray(const ref actual: [1..6] bigint,
                     const ref expected: [1..6] bigint): bool {
  for position in 1..6 do
    if actual[position] != expected[position] then return false;
  return true;
}

proc calculationForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY;
  if caseNumber == 2 then return FOUNDATION_DAY + 2;
  if caseNumber == 3 then return FOUNDATION_DAY + 12345;
  if caseNumber >= 4 && caseNumber <= 6 then return FOUNDATION_DAY;
  halt("Невідомий тестовий випадок Stage 19.");
  return FOUNDATION_DAY;
}

proc targetForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY + 1;
  if caseNumber == 2 then return FOUNDATION_DAY - 3;
  if caseNumber == 3 then return FOUNDATION_DAY + 67890;
  if caseNumber == 4 then return FOUNDATION_DAY;
  if caseNumber == 5 then return FOUNDATION_DAY + 550;
  if caseNumber == 6 then return FOUNDATION_DAY + 1006;
  halt("Невідомий тестовий випадок Stage 19.");
  return FOUNDATION_DAY;
}

proc testPatch09PositionAliases() {
  const stones = buildStones();
  const coefficients: [1..3] int = [3, 5, 7];
  var aliasChecks = 0;
  var activeChecks = 0;
  var zeroChecks = 0;
  var legacyDivergences = 0;
  var legacyAgreements = 0;

  for caseNumber in 1..6 {
    const c = calculationForCase(caseNumber);
    const t = targetForCase(caseNumber);
    const discovery = makeDiscovery09Context(c, t);
    const patched = makePatch09Context(c, t);
    const expectedBowls = initialBowls(workCounts(c, t));
    const expectedOrder = permutationUnrank1(patched.patch08OneBasedOrderNumber:int);
    const i = patched.patch07InputIndex;
    const drop = patched.patch08DropValue;

    check(discovery.status == MonsterStatus.discovery09Only &&
          discovery.phase == MonsterPhase.stoppedAtDiscovery09Boundary &&
          patched.status == MonsterStatus.patch09Only &&
          patched.phase == MonsterPhase.stoppedAtPatch09Boundary,
          "Stage19 починається з Discovery09 і зупиняється на межі Patch09");
    check(i == 1 && patched.patch08HasOrder && !patched.patch08OutOfRange &&
          patched.patch08LegacyRank0 >= 0 && patched.patch08LegacyRank0 <= 719 &&
          sameOrder(patched.patch08Order, expectedOrder),
          "Patch09 отримує правильний порядок Patch08 для першої краплі");
    check(sameBigintArray(patched.discovery09Pours, discovery.discovery09Pours),
          "Збережено без змін слід дефекту фіксованих чаш Stage18");
    check(sameBigintArray(patched.discovery09OldBowls, expectedBowls),
          "Вміст шести чаш відповідає нормативному еталону");

    check(discovery.branchTrace.size == 18 &&
          patched.branchTrace.size == 19 &&
          patched.branchTrace[18] == "PATCH_09_POSITION_TO_BOWL_ALIAS",
          "Для Patch09 додано лише одну точку трасування");
    check(discovery.metrics.size == 26 &&
          patched.metrics.size == 28 &&
          patched.metrics.get("patch09.calls", 0) == 1 &&
          patched.metrics.get("bowlAlias.calls", 0) == 1,
          "Додано лише два вимірювання Patch09");

    writeln("STAGE_19_PATCH_INPUT|", caseNumber, "|", c, "|", t, "|",
            drop, "|", patched.patch08LegacyRank0);
    for pos in 1..6 {
      const id = expectedOrder[pos];
      const alias = patched.patch09BowlAlias[pos];
      check(alias == id, "Значення alias[position] дорівнює order[position]");
      aliasChecks += 1;
      check(patched.discovery09OldBowls[id] == expectedBowls[id],
            "Звернення за псевдонімом дає вміст чаші з правильним ідентифікатором");

      if pos <= 3 {
        const factor = stones[i].value(pos);
        const legacy = save(square(drop) + factor * expectedBowls[pos] +
                            coefficients[pos] * i);
        const expected = save(square(drop) + factor * expectedBowls[id] +
                              coefficients[pos] * i);
        check(discovery.discovery09Pours[pos] == legacy,
              "Маршрут Stage18 досі читає фіксовану чашу");
        check(patched.patch09Pours[pos] == expected,
              "Patch09 читає чашу за псевдонімом замість фіксованого ідентифікатора");
        if legacy != expected then legacyDivergences += 1;
        else legacyAgreements += 1;
        activeChecks += 1;
      } else {
        check(patched.patch09Pours[pos] == 0,
              "Позиції 4–6 залишаються без доливання");
        zeroChecks += 1;
      }

      writeln("STAGE_19_ALIAS|", caseNumber, "|", pos, "|", alias);
      writeln("STAGE_19_POUR|", caseNumber, "|", pos, "|", alias, "|",
              patched.discovery09OldBowls[alias], "|", patched.patch09Pours[pos]);
    }
  }

  check(aliasChecks == 36, "Перевірено всі 36 зіставлень псевдонімів");
  check(activeChecks == 18 && zeroChecks == 18,
        "Перевірено 18 доливань і 18 позицій без доливання");
  check(legacyDivergences == 13 && legacyAgreements == 5,
        "Збережено слід дефекту Stage18 із 13 розбіжностями та 5 збігами");
}

proc main() {
  writeln("Stage 19 PATCH09 — псевдоніми позицій чаш");
  testPatch09PositionAliases();
  if failures != 0 then
    halt("STAGE_19_PATCH09_FAILED: кількість помилок=" + failures:string);
  writeln("STAGE_19_CHECKS=", checks);
  writeln("STAGE_19_PATCH09_GREEN=PASS");
}
