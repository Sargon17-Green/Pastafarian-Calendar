use BigInteger;
use ExactMath only FOUNDATION_DAY, regularMod, save, square;
use Discovery09Adapter;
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
  if caseNumber >= 4 && caseNumber <= 6 then return FOUNDATION_DAY;
  halt("Невідомий тестовий випадок Stage 18.");
  return FOUNDATION_DAY;
}

proc targetForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY + 1;
  if caseNumber == 2 then return FOUNDATION_DAY - 3;
  if caseNumber == 3 then return FOUNDATION_DAY + 67890;
  if caseNumber == 4 then return FOUNDATION_DAY;
  if caseNumber == 5 then return FOUNDATION_DAY + 550;
  if caseNumber == 6 then return FOUNDATION_DAY + 1006;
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
        "Ранг rank0=0 обернено на rank0=719, що дає останню лексикографічну перестановку");
  check(last.inputRank0 == 719 && last.reverseRank0 == 0 &&
        last.hasOrder && !last.outOfRange && isPermutation(last.order) &&
        sameOrder(last.order, canonicalFirst) &&
        !sameOrder(last.order, canonicalLast),
        "Ранг rank0=719 обернено на rank0=0, що дає першу лексикографічну перестановку");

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
    // Архівна діагностика рангу виконується тільки в тесті.
    const diagnostic = legacyReverseLexicographicOrder(after.patch08LegacyRank0);
    const expectedDiagnosticOrder = permutationUnrank1(expectedReverseRank0:int + 1);
    const divergent = !sameOrder(diagnostic.order, canonicalOrder);

    check(before.status == MonsterStatus.patch08Only &&
          before.phase == MonsterPhase.stoppedAtPatch08Boundary &&
          after.status == MonsterStatus.discovery09Only &&
          after.phase == MonsterPhase.stoppedAtDiscovery09Boundary,
          "Discovery09 починається з Patch08 і зупиняється на власній межі");
    check(after.patch08DropValue == before.patch08DropValue &&
          after.patch08OneBasedOrderNumber == before.patch08OneBasedOrderNumber &&
          after.patch08LegacyRank0 == before.patch08LegacyRank0 &&
          sameOrder(after.patch08Order, before.patch08Order),
          "Збережено без змін успішний результат Stage17");
    check(diagnostic.inputRank0 == expectedRank0 &&
          diagnostic.inputRank0 == after.patch08LegacyRank0 &&
          diagnostic.reverseRank0 == expectedReverseRank0 &&
          diagnostic.reverseRank0 == 719 - diagnostic.inputRank0,
          "Історичний маршрут обертає rank0 за формулою 719-rank0");
    check(diagnostic.hasOrder && !diagnostic.outOfRange &&
          isPermutation(diagnostic.order),
          "Обернений порядок залишається допустимою перестановкою в межах діапазону");
    check(sameOrder(diagnostic.order, expectedDiagnosticOrder),
          "Діагностична перестановка збігається з незалежним порядком для зворотного рангу");
    check(divergent,
          "Очікувана розбіжність між оберненим порядком і нормативним лексикографічним порядком");
    check(after.discovery08RawRank0 > 719 &&
          after.discovery08OutOfRange && !after.discovery08HasOrder,
          "Збережено слід дефекту Stage16");
    check(after.patch07VisibleDropHasValue &&
          after.patch07GrindsCompleted == 11 &&
          after.patch07Value == before.patch07Value,
          "Збережено результат Stage15");
    check(!after.discovery07VisibleDropHasValue &&
          after.discovery07GrindsCompleted == 10 &&
          after.discovery07MissingGrindIndex == 11 &&
          after.discovery07PartialValue == before.discovery07PartialValue,
          "Збережено слід дефекту Stage14");
    check(after.discovery06ExpectedRedCount == 3 &&
          after.discovery06MatchCount == 0 &&
          after.discovery06MissingSlots[1] == 0 &&
          after.discovery06MissingSlots[2] == -2 &&
          after.discovery06MissingSlots[3] == -6,
          "Збережено слід дефекту Stage12");
    check(after.patch06HiddenMappingCount == before.patch06HiddenMappingCount &&
          after.patch06PositiveReadCount == before.patch06PositiveReadCount &&
          after.legacyPriorInvocationCount == before.legacyPriorInvocationCount,
          "Збережено зіставлення Stage13 і виклики LegacyPrior");
    check(before.branchTrace.size == 17 &&
          after.branchTrace.size == 18 &&
          after.branchTrace[17] == "DISCOVERY_09_FIXED_BOWL_POURS",
          "Для Discovery09 додано лише одну точку трасування");
    check(before.metrics.size == 24 &&
          after.metrics.size == before.metrics.size + 2 &&
          after.metrics.get("discovery09.calls", 0) == 1 &&
          after.metrics.get("legacyFixedBowlPours.calls", 0) == 1,
          "Додано лише два вимірювання Discovery09");

    var hasOrderFlag = 0;
    var outOfRangeFlag = 0;
    var divergentFlag = 0;
    if diagnostic.hasOrder then hasOrderFlag = 1;
    if diagnostic.outOfRange then outOfRangeFlag = 1;
    if divergent then divergentFlag = 1;
    writeln("STAGE_18_DROP|", caseNumber, "|", after.patch08DropValue);
    writeln("STAGE_18_ONE_BASED|", caseNumber, "|", after.patch08OneBasedOrderNumber);
    writeln("STAGE_18_INPUT_RANK0|", caseNumber, "|", diagnostic.inputRank0);
    writeln("STAGE_18_REVERSE_RANK0|", caseNumber, "|", diagnostic.reverseRank0);
    writeln("STAGE_18_ORDER|", caseNumber, "|",
            diagnostic.order[1], "|", diagnostic.order[2], "|",
            diagnostic.order[3], "|", diagnostic.order[4], "|",
            diagnostic.order[5], "|", diagnostic.order[6]);
    writeln("STAGE_18_RESULT|", caseNumber, "|",
            hasOrderFlag, "|", outOfRangeFlag, "|", divergentFlag);
  }
}

proc testFixedBowlPours() {
  const stones = buildStones();
  const coefficients: [1..3] int = [3, 5, 7];
  var mismatches = 0;
  var controls = 0;

  for caseNumber in 1..6 {
    const c = calculationForCase(caseNumber);
    const t = targetForCase(caseNumber);
    const ctx = makeDiscovery09Context(c, t);
    const expectedBowls = initialBowls(workCounts(c, t));
    const drop = ctx.patch08DropValue;
    const i = ctx.patch07InputIndex;
    const expectedOrder = permutationUnrank1(ctx.patch08OneBasedOrderNumber:int);
    check(i == 1 && ctx.status == MonsterStatus.discovery09Only &&
          ctx.phase == MonsterPhase.stoppedAtDiscovery09Boundary &&
          sameOrder(ctx.patch08Order, expectedOrder), "Вхід із Patch08 для першої краплі");
    if caseNumber == 5 then check(ctx.patch08LegacyRank0 == 0, "Контроль прямого порядку");
    if caseNumber == 6 then check(ctx.patch08LegacyRank0 == 719, "Контроль зворотного порядку");

    writeln("STAGE_18_POUR_INPUT|", caseNumber, "|", c, "|", t, "|", drop, "|", ctx.patch08LegacyRank0);
    for pos in 1..6 {
      const id = expectedOrder[pos];
      const observed = ctx.discovery09Pours[pos];
      check(ctx.discovery09OldBowls[pos] == expectedBowls[pos], "Початковий вміст чаші");
      if pos <= 3 {
        const factor = stones[i].value(pos);
        const fixedPour = save(square(drop) + factor * expectedBowls[pos] + coefficients[pos] * i);
        const orderedPour = save(square(drop) + factor * expectedBowls[id] + coefficients[pos] * i);
        check(observed == fixedPour, "Місткість взято з чаші з фіксованим номером");
        check((observed != orderedPour) == (pos != id), "Розбіжність тільки для зміщеної позиції");
        if observed != orderedPour then mismatches += 1; else controls += 1;
      } else {
        check(observed == 0, "Позиції 4–6 не отримують доливання");
      }
      writeln("STAGE_18_POUR|", caseNumber, "|", pos, "|", ctx.patch08Order[pos],
              "|", ctx.discovery09OldBowls[pos], "|", observed);
    }
  }
  check(mismatches == 13 && controls == 5, "13 розбіжностей та 5 збігів серед 18 активних позицій");
}

proc main() {
  writeln("Stage 18 DISCOVERY09: доливання з фіксованих чаш");
  testReverseRankBoundaryControls();
  testDiscovery09Route();
  testFixedBowlPours();

  if failures != 0 then
    halt("STAGE_18_DISCOVERY09_FAILED: кількість помилок=" + failures:string);

  writeln("STAGE_18_CHECKS=", checks);
  writeln("STAGE_18_FIXED_POURS_EXPECTED_RED=CONFIRMED");
  writeln("STAGE_18_DISCOVERY09_EXPECTED_RED=CONFIRMED");
  halt("DISCOVERY09_EXPECTED_RED: фіксовані ідентифікатори чаш не відповідають порядку доливання");
}
