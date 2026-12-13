use BigInteger;
use ExactMath only FOUNDATION_DAY, regularMod;
use NormativeOracle only permutationUnrank1;
use MonsterBootstrap;

var checks = 0;
var failures = 0;

proc check(condition: bool, description: string) {
  checks += 1;
  if condition then writeln("ГАРАЗД: ", description);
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
  var seen: [1..6] bool = false;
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
  halt("Невідомий тестовий випадок Stage 17.");
  return FOUNDATION_DAY;
}

proc targetForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY + 1;
  if caseNumber == 2 then return FOUNDATION_DAY - 3;
  if caseNumber == 3 then return FOUNDATION_DAY + 67890;
  if caseNumber == 4 then return FOUNDATION_DAY;
  halt("Невідомий тестовий випадок Stage 17.");
  return FOUNDATION_DAY;
}

proc testPatch08Normalization() {
  for caseNumber in 1..4 {
    const calculationDay = calculationForCase(caseNumber);
    const targetDay = targetForCase(caseNumber);
    const before = makeDiscovery08Context(calculationDay, targetDay);
    const after = makePatch08Context(calculationDay, targetDay);
    const expectedOneBased = regularMod(after.patch08DropValue - 1, 720) + 1;
    const expectedRank0 = expectedOneBased - 1;
    const expectedOrder = permutationUnrank1(expectedOneBased:int);

    check(before.status == MonsterStatus.discovery08Only &&
          after.status == MonsterStatus.patch08Only &&
          after.phase == MonsterPhase.stoppedAtPatch08Boundary,
          "Patch08 починається з Discovery08 і зупиняється на власній межі");
    check(after.patch08DropValue == before.discovery08DropValue &&
          after.patch08DropValue == after.patch07Value,
          "Patch08 використовує те саме прийняте значення краплі");
    check(after.patch08OneBasedOrderNumber == expectedOneBased &&
          after.patch08OneBasedOrderNumber >= 1 &&
          after.patch08OneBasedOrderNumber <= 720,
          "Перший крок дає порядковий номер у межах 1..720 з відліком від одиниці");
    check(after.patch08LegacyRank0 == expectedRank0 &&
          after.patch08LegacyRank0 >= 0 &&
          after.patch08LegacyRank0 <= 719,
          "Другий крок дає допустиму позицію з відліком від нуля");
    check(after.patch08HasOrder && !after.patch08OutOfRange &&
          isPermutation(after.patch08Order),
          "oldPermutationUnrank0 повертає допустиму перестановку після нормалізації");
    check(sameOrder(after.patch08Order, expectedOrder),
          "Порядок чаш відповідає нормативному еталону");
    check(after.discovery08RawRank0 == after.discovery08DropValue - 1 &&
          after.discovery08RawRank0 > 719 &&
          after.discovery08OutOfRange &&
          !after.discovery08HasOrder,
          "Доказ очікуваної розбіжності Stage16 збережено");
    check(after.patch07VisibleDropHasValue &&
          after.patch07GrindsCompleted == 11 &&
          after.patch07Value == before.patch07Value,
          "Збережено результат Stage15");
    check(!after.discovery07VisibleDropHasValue &&
          after.discovery07GrindsCompleted == 10 &&
          after.discovery07MissingGrindIndex == 11 &&
          after.discovery07PartialValue == before.discovery07PartialValue,
          "Доказ Stage14 збережено");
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
    check(before.branchTrace.size == 16 &&
          after.branchTrace.size == 17 &&
          after.branchTrace[16] == "PATCH_08_ONE_BASED_RANK_NORMALIZATION",
          "Для Patch08 додано лише одну точку трасування");
    check(before.metrics.size == 22 &&
          after.metrics.size == 24 &&
          after.metrics.get("patch08.calls", 0) == 1 &&
          after.metrics.get("patch08PermutationOrder.calls", 0) == 1,
          "Додано лише два вимірювання Patch08");

    var hasOrderFlag = 0;
    var outOfRangeFlag = 0;
    if after.patch08HasOrder then hasOrderFlag = 1;
    if after.patch08OutOfRange then outOfRangeFlag = 1;
    writeln("STAGE_17_DROP|", caseNumber, "|", after.patch08DropValue);
    writeln("STAGE_17_ONE_BASED|", caseNumber, "|", after.patch08OneBasedOrderNumber);
    writeln("STAGE_17_LEGACY_RANK0|", caseNumber, "|", after.patch08LegacyRank0);
    writeln("STAGE_17_ORDER|", caseNumber, "|",
            after.patch08Order[1], "|", after.patch08Order[2], "|",
            after.patch08Order[3], "|", after.patch08Order[4], "|",
            after.patch08Order[5], "|", after.patch08Order[6]);
    writeln("STAGE_17_RESULT|", caseNumber, "|", hasOrderFlag, "|", outOfRangeFlag);
  }
}

proc main() {
  writeln("Stage 17 PATCH08 — явна нормалізація за модулем із відліком від одиниці");
  testPatch08Normalization();
  if failures != 0 then halt("STAGE_17_PATCH08_FAILED: кількість помилок=" + failures:string);
  writeln("STAGE_17_CHECKS=", checks);
  writeln("STAGE_17_PATCH08_GREEN=PASS");
}
