use BigInteger;
use ExactMath only FOUNDATION_DAY;
use LegacyStoneMutation only StoneState;
use LegacyHiddenDrops only HiddenWorkCounts, hiddenByNearness;
use LegacyPrior only legacyPrior;
use Patch06Adapter only priorPatch;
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
  halt("Невідомий тестовий випадок Stage 13.");
  return FOUNDATION_DAY;
}

proc targetForCase(caseNumber: int): bigint {
  if caseNumber == 1 then return FOUNDATION_DAY + 1;
  if caseNumber == 2 then return FOUNDATION_DAY - 3;
  if caseNumber == 3 then return FOUNDATION_DAY + 67890;
  if caseNumber == 4 then return FOUNDATION_DAY;
  halt("Невідомий тестовий випадок Stage 13.");
  return FOUNDATION_DAY;
}

proc testPriorPatchHelperBranches() {
  var store: [1..46] bigint;
  var hiddenStore: [1..7] bigint;
  for i in 1..46 do store[i] = i * 101;
  for k in 1..7 do hiddenStore[8-k] = k * 1000;

  const p1 = priorPatch(store, hiddenStore, 2, 1);
  const p3 = priorPatch(store, hiddenStore, 4, 1);
  const p43 = priorPatch(store, hiddenStore, 46, 3);
  const p45 = priorPatch(store, hiddenStore, 46, 1);

  check(p1.hasValue && p1.slot == 1 && p1.value == 101 &&
        p1.sourceKind == 1 && p1.hiddenIndex == 0,
        "positive slot 1 delegates to raw LegacyPrior");
  check(p3.hasValue && p3.slot == 3 && p3.value == 303 &&
        p3.sourceKind == 1 && p3.hiddenIndex == 0,
        "positive slot 3 delegates to raw LegacyPrior");
  check(p43.hasValue && p43.slot == 43 && p43.value == 4343 &&
        p43.sourceKind == 1 && p43.hiddenIndex == 0,
        "positive slot 43 delegates to raw LegacyPrior");
  check(p45.hasValue && p45.slot == 45 && p45.value == 4545 &&
        p45.sourceKind == 1 && p45.hiddenIndex == 0,
        "positive slot 45 delegates to raw LegacyPrior");

  writeln("STAGE_13_HELPER_VALID|2|1|", p1.slot, "|", p1.value, "|", p1.sourceKind);
  writeln("STAGE_13_HELPER_VALID|4|1|", p3.slot, "|", p3.value, "|", p3.sourceKind);
  writeln("STAGE_13_HELPER_VALID|46|3|", p43.slot, "|", p43.value, "|", p43.sourceKind);
  writeln("STAGE_13_HELPER_VALID|46|1|", p45.slot, "|", p45.value, "|", p45.sourceKind);

  for k in 1..7 {
    const result = priorPatch(store, hiddenStore, 1, k);
    check(result.hasValue && result.slot == 1-k &&
          result.hiddenIndex == k && result.sourceKind == 2 &&
          result.value == k * 1000,
          "nonpositive slot maps to hiddenK=1-slot");
    writeln("STAGE_13_HELPER_HIDDEN|", k, "|",
            result.slot, "|", result.hiddenIndex, "|",
            result.value, "|", result.sourceKind);
  }

  const stillMissing = legacyPrior(store, 1, 1);
  check(!stillMissing.hasValue && stillMissing.slot == 0 &&
        stillMissing.value == 0,
        "raw Stage12 LegacyPrior scar remains unchanged");
}

proc testPatch06ProductionRoute() {
  const referenceStones = buildStones();

  for caseNumber in 1..4 {
    const calculationDay = calculationForCase(caseNumber);
    const targetDay = targetForCase(caseNumber);
    const context = makePatch06Context(calculationDay, targetDay);
    const expectedCounts = workCounts(calculationDay, targetDay);
    const expectedHidden = buildHiddenDrops(expectedCounts, referenceStones);

    check(context.status == MonsterStatus.patch06Only &&
          context.phase == MonsterPhase.stoppedAtPatch06Boundary,
          "Patch06 завершився на окремій межі");
    check(sameCounts(context.discovery05Counts, expectedCounts),
          "Patch06 зберігає нормативні WorkCounts");
    check(context.patch06HiddenMappingCount == 7 &&
          context.patch06PositiveReadCount == 1,
          "Patch06 виконує сім hidden mappings та один positive read");
    check(context.patch06PositiveProbeHasValue &&
          context.patch06PositiveProbeSlot == 1 &&
          context.patch06PositiveProbeSourceKind == 1 &&
          context.patch06PositiveProbeValue == context.discovery06DropStore[1] &&
          context.patch06PositiveProbeValue == expectedHidden[1],
          "positive slot продовжує використовувати LegacyPrior без зміни семантики");

    check(context.discovery06ExpectedRedCount == 3 &&
          context.discovery06MatchCount == 0 &&
          context.legacyPriorInvocationCount == 5,
          "Stage12 expected-red scar збережено, один додатковий raw positive call");

    for k in 1..7 {
      check(context.patch06MappedHasValue[k] &&
            context.patch06MappedSlots[k] == 1-k &&
            context.patch06MappedHiddenIndexes[k] == k &&
            context.patch06MappedSourceKinds[k] == 2 &&
            context.patch06MappedValues[k] == expectedHidden[k],
            "Patch06 maps slot 1-k to normative hidden drop k");
      writeln("STAGE_13_MAPPED|", caseNumber, "|",
              k, "|", context.patch06MappedValues[k]);
    }

    writeln("STAGE_13_POSITIVE|", caseNumber, "|2|1|",
            context.patch06PositiveProbeSlot, "|",
            context.patch06PositiveProbeValue, "|",
            context.patch06PositiveProbeSourceKind);
    writeln("STAGE_13_COUNTS|", caseNumber, "|",
            context.patch06HiddenMappingCount, "|",
            context.patch06PositiveReadCount);
  }
}

proc testRouteIsolation() {
  const calculationDay = FOUNDATION_DAY;
  const targetDay = FOUNDATION_DAY + 1;
  const before = makeDiscovery06Context(calculationDay, targetDay);
  const after = makePatch06Context(calculationDay, targetDay);

  check(before.status == MonsterStatus.discovery06Only &&
        after.status == MonsterStatus.patch06Only,
        "Stage12 Discovery06 та Stage13 Patch06 мають окремі status");
  check(before.branchTrace.size == 12 &&
        after.branchTrace.size == 13 &&
        after.branchTrace[12] == "PATCH_06_MAP_NONPOSITIVE_PRIORS_TO_HIDDEN",
        "додано лише одну подію трасування Patch06");
  if before.branchTrace.size == 12 && after.branchTrace.size == 13 {
    for i in 0..11 {
      check(after.branchTrace[i] == before.branchTrace[i],
            "історичний trace prefix Stage1–12 збережено");
    }
  }

  check(before.metrics.size == 14 && after.metrics.size == 16 &&
        after.metrics.get("patch06.calls", 0) == 1 &&
        after.metrics.get("priorPatch.calls", 0) == 8 &&
        after.metrics.get("legacyPrior.calls", 0) == 5,
        "Patch06 додає лише власні метрики та один raw positive read");

  check(after.discovery06DropStore[1] == before.discovery06DropStore[1] &&
        after.discovery06MissingSlots[1] == before.discovery06MissingSlots[1] &&
        after.discovery06MissingSlots[2] == before.discovery06MissingSlots[2] &&
        after.discovery06MissingSlots[3] == before.discovery06MissingSlots[3] &&
        after.discovery06ExpectedRedCount == 3 &&
        after.discovery06MatchCount == 0,
        "Stage12 visible-only history scar не змінено");

  for k in 1..7 {
    check(hiddenByNearness(after.patch05HiddenStorage, k) ==
          hiddenByNearness(before.patch05HiddenStorage, k),
          "Stage11 corrected hidden values не змінено");
    check(hiddenByNearness(after.discovery05HiddenStorage, k) ==
          hiddenByNearness(before.discovery05HiddenStorage, k),
          "Stage10 legacy hidden scar не змінено");
  }

  for i in 1..46 {
    check(sameState(after.discovery04StoneTable[i],
                    before.discovery04StoneTable[i]),
          "Stage8 historical stone table не змінено");
    check(sameState(after.patch04StoneTable[i],
                    before.patch04StoneTable[i]),
          "Stage9 corrected stone table не змінено");
  }
}

proc main() {
  writeln("Stage 13 PATCH06: map nonpositive prior slots to hidden history");
  testPriorPatchHelperBranches();
  testPatch06ProductionRoute();
  testRouteIsolation();

  if failures != 0 then
    halt("STAGE_13_PATCH_06_FAILED: кількість помилок=" + failures:string);

  writeln("STAGE_13_CHECKS=", checks);
  writeln("STAGE_13_PATCH_06_RESULT=PASS");
}
