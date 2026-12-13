use BigInteger;
use ExactMath only FOUNDATION_DAY;
use LegacyPrior;
use LegacyHiddenDrops only hiddenByNearness;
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

proc testVisibleOnlyLegacyHelper() {
  var store: [1..46] bigint;
  for i in 1..46 do store[i] = i * 101;

  const one = legacyPrior(store, 2, 1);
  const three = legacyPrior(store, 4, 1);
  const far = legacyPrior(store, 46, 3);
  const last = legacyPrior(store, 46, 1);

  check(one.hasValue && one.slot == 1 && one.value == 101,
        "legacyPrior читає валідний видимий слот 1");
  check(three.hasValue && three.slot == 3 && three.value == 303,
        "legacyPrior читає валідний видимий слот 3");
  check(far.hasValue && far.slot == 43 && far.value == 4343,
        "legacyPrior читає валідний далекий видимий слот 43");
  check(last.hasValue && last.slot == 45 && last.value == 4545,
        "legacyPrior читає валідний крайній видимий слот 45");

  writeln("STAGE_12_VALID|2|1|", one.slot, "|1|", one.value);
  writeln("STAGE_12_VALID|4|1|", three.slot, "|1|", three.value);
  writeln("STAGE_12_VALID|46|3|", far.slot, "|1|", far.value);
  writeln("STAGE_12_VALID|46|1|", last.slot, "|1|", last.value);

  const backs: [1..3] int = [1, 3, 7];
  const slots: [1..3] int = [0, -2, -6];
  for caseNumber in 1..3 {
    const result = legacyPrior(store, 1, backs[caseNumber]);
    check(result.slot == slots[caseNumber] &&
          !result.hasValue && result.value == 0,
          "Історична функція для видимих крапель повертає missing для недодатної позиції");
  }
}

proc testDiscovery06ProductionAndExpectedRed() {
  const calculationDay = FOUNDATION_DAY;
  const targetDay = FOUNDATION_DAY + 1;
  const context = makeDiscovery06Context(calculationDay, targetDay);
  const referenceStones = buildStones();
  const expectedCounts = workCounts(calculationDay, targetDay);
  const expectedHidden = buildHiddenDrops(expectedCounts, referenceStones);

  check(context.status == MonsterStatus.discovery06Only &&
        context.phase == MonsterPhase.stoppedAtDiscovery06Boundary,
        "Discovery 06 зупиняється на власній межі");
  check(context.discovery06ProductionProbeCalls == 1 &&
        context.legacyPriorProbeI == 2 &&
        context.legacyPriorProbeBack == 1 &&
        context.discovery06ProductionProbeSlot == 1 &&
        context.legacyPriorProbeSlot == 1 &&
        context.legacyPriorProbeHasValue &&
        context.legacyPriorProbeValue == expectedHidden[1],
        "Виробнича проба i=2/back=1 справді читає видиму позицію 1 зі значенням hidden1 із Patch05");
  check(context.discovery06ExpectedRedCount == 3 &&
        context.discovery06MatchCount == 0 &&
        context.legacyPriorInvocationCount == 4,
        "Рівно три випадки відсутньої історії й одна допустима виробнича проба");

  const expectedBacks: [1..3] int = [1, 3, 7];
  const expectedSlots: [1..3] int = [0, -2, -6];
  const expectedHiddenLabels: [1..3] int = [1, 3, 7];

  for caseNumber in 1..3 {
    const slot = expectedSlots[caseNumber];
    var hasValueFlag = 0;
    if context.discovery06MissingHasValue[caseNumber] then hasValueFlag = 1;
    check(context.discovery06MissingI[caseNumber] == 1 &&
          context.discovery06MissingBacks[caseNumber] == expectedBacks[caseNumber] &&
          context.discovery06MissingSlots[caseNumber] == slot &&
          !context.discovery06MissingHasValue[caseNumber] &&
          context.discovery06MissingValues[caseNumber] == 0,
          "Discovery06 зберігає відсутню позицію без підстановки прихованої краплі");
    writeln("STAGE_12_MISSING|", caseNumber, "|1|",
            expectedBacks[caseNumber], "|", slot, "|",
            hasValueFlag, "|", context.discovery06MissingValues[caseNumber],
            "|", expectedHiddenLabels[caseNumber]);
  }

  var probeFlag = 0;
  if context.legacyPriorProbeHasValue then probeFlag = 1;
  writeln("STAGE_12_PROBE|2|1|",
          context.discovery06ProductionProbeSlot, "|",
          probeFlag, "|", context.legacyPriorProbeValue);
  writeln("STAGE_12_COUNTS|",
          context.discovery06ExpectedRedCount, "|",
          context.discovery06MatchCount, "|0,-2,-6");

  check(context.legacyPriorI == 1 &&
        context.legacyPriorBack == 7 &&
        context.legacyPriorSlot == -6 &&
        !context.legacyPriorHasValue &&
        context.legacyPriorValue == 0,
        "Збережено слід останнього дефекту legacyPrior в межах конкретного виклику");
  check(context.metrics.get("discovery06.calls", 0) == 1 &&
        context.metrics.get("discovery06.productionProbe.calls", 0) == 1 &&
        context.metrics.get("legacyPrior.calls", 0) == 4,
        "Метрики Discovery06 відображають одну виробничу пробу й чотири виклики");
}

proc testRouteIsolation() {
  const calculationDay = FOUNDATION_DAY;
  const targetDay = FOUNDATION_DAY + 1;
  const before = makePatch05Context(calculationDay, targetDay);
  const after = makeDiscovery06Context(calculationDay, targetDay);

  check(before.status == MonsterStatus.patch05Only &&
        after.status == MonsterStatus.discovery06Only,
        "Stage11 Patch05 та Stage12 Discovery06 мають окремі стани");
  check(before.branchTrace.size == 11 &&
        after.branchTrace.size == 12 &&
        after.branchTrace[11] == "DISCOVERY_06_VISIBLE_ONLY_LEGACY_PRIOR",
        "додано лише одну подію трасування Stage12");
  if before.branchTrace.size == 11 && after.branchTrace.size == 12 {
    for i in 0..10 {
      check(after.branchTrace[i] == before.branchTrace[i],
            "Збережено початок історичної траси Stage1–11");
    }
  }

  check(before.metrics.size == 11 && after.metrics.size == 14,
        "Stage12 додає лише три нові ключі метрик");
  for key in ["bootstrap.calls", "discovery01.calls", "patch01.calls",
              "discovery02.calls", "patch02.calls", "discovery03.calls",
              "patch03.calls", "discovery04.calls", "patch04.calls",
              "discovery05.calls", "patch05.calls"] {
    check(before.metrics.get(key, 0) == 1 &&
          after.metrics.get(key, 0) == 1,
          "попередню метрику збережено");
  }

  for k in 1..7 {
    check(hiddenByNearness(after.patch05HiddenStorage, k) ==
          hiddenByNearness(before.patch05HiddenStorage, k),
          "Виправлений результат Patch05 для прихованих крапель збережено");
    check(hiddenByNearness(after.discovery05HiddenStorage, k) ==
          hiddenByNearness(before.discovery05HiddenStorage, k),
          "Збережено слід історичного дефекту Discovery05");
  }
}

proc main() {
  writeln("Stage 12 DISCOVERY06 — історичний пошук попередніх крапель лише серед видимих");
  testVisibleOnlyLegacyHelper();
  testDiscovery06ProductionAndExpectedRed();
  testRouteIsolation();

  if failures != 0 then
    halt("STAGE_12_DISCOVERY_06_FAILED: кількість помилок=" + failures:string);

  writeln("STAGE_12_CHECKS=", checks);
  writeln("STAGE_12_DISCOVERY06_EXPECTED_RED=CONFIRMED");
  halt("DISCOVERY06_EXPECTED_RED: legacyPrior не знаходить позицій із недодатними номерами в історії видимих крапель");
}
