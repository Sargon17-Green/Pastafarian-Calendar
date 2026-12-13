use BigInteger;
use ExactMath only FOUNDATION_DAY, M, absBig;
use LegacyDayTag;
use MonsterBootstrap;

var checks = 0;
var failures = 0;
var cases = 0;
var divergences = 0;
var controls = 0;

proc check(condition: bool, description: string) {
  checks += 1;
  if condition then
    writeln("ГАРАЗД: ", description);
  else {
    failures += 1;
    writeln("ПОМИЛКА: ", description);
  }
}

proc expectedDayTag(const ref day: bigint): bigint {
  const offset = absBig(day - FOUNDATION_DAY);
  if day < FOUNDATION_DAY then return 2 * offset;
  return 2 * offset + 1;
}

proc absoluteDifference(const ref left: bigint,
                        const ref right: bigint): bigint {
  const delta = left - right;
  if delta < 0 then return -delta;
  return delta;
}

proc testPreviousRoutes() {
  const f = FOUNDATION_DAY;

  const bootstrap = makeBootstrapContext(f, f);
  check(bootstrap.status == MonsterStatus.bootstrapOnly &&
        bootstrap.phase == MonsterPhase.stoppedAtBootstrapBoundary &&
        bootstrap.branchTrace.size == 1 &&
        bootstrap.metrics.size == 1 &&
        !bootstrap.metrics.contains("discovery03.calls"),
        "Bootstrap залишається ізольованим");

  const discovery01 = makeDiscovery01Context(f, f, M);
  check(discovery01.status == MonsterStatus.discoveryOnly &&
        discovery01.phase == MonsterPhase.stoppedAtDiscovery01Boundary &&
        discovery01.branchTrace.size == 2 &&
        discovery01.metrics.size == 2 &&
        !discovery01.metrics.contains("discovery03.calls"),
        "Збережено Discovery 01 і слід попереднього дефекту");

  const patch01 = makePatch01Context(f, f, M);
  check(patch01.status == MonsterStatus.patch01Only &&
        patch01.phase == MonsterPhase.stoppedAtPatch01Boundary &&
        patch01.patch01CorrectedOutput == M &&
        patch01.branchTrace.size == 3 &&
        patch01.metrics.size == 3 &&
        !patch01.metrics.contains("discovery03.calls"),
        "Patch 01 залишається без змін");

  const discovery02 = makeDiscovery02Context(f, f, f);
  check(discovery02.status == MonsterStatus.discovery02Only &&
        discovery02.phase == MonsterPhase.stoppedAtDiscovery02Boundary &&
        discovery02.discovery02LegacyOutput == 0 &&
        discovery02.branchTrace.size == 4 &&
        discovery02.metrics.size == 4 &&
        !discovery02.metrics.contains("discovery03.calls"),
        "Discovery 02 зберігає історичну парну мітку");

  const patch02 = makePatch02Context(f, f, f);
  check(patch02.status == MonsterStatus.patch02Only &&
        patch02.phase == MonsterPhase.stoppedAtPatch02Boundary &&
        patch02.discovery02LegacyOutput == 0 &&
        patch02.patch02CorrectedOutput == 1 &&
        patch02.branchTrace.size == 5 &&
        patch02.metrics.size == 5 &&
        !patch02.metrics.contains("discovery03.calls"),
        "Patch 02 залишається ізольованим і зберігає виправлення мітки");
}

proc testPair(const ref calculationDay: bigint,
              const ref targetDay: bigint) {
  const ctx = makeDiscovery03Context(calculationDay, targetDay);
  const targetContext = makePatch02Context(calculationDay, targetDay, targetDay);
  const expectedCalculationTag = expectedDayTag(calculationDay);
  const expectedTargetTag = expectedDayTag(targetDay);
  const expectedLegacy =
    absoluteDifference(expectedCalculationTag, expectedTargetTag);
  const chronological = absoluteDifference(calculationDay, targetDay) + 1;

  check(ctx.status == MonsterStatus.discovery03Only &&
        ctx.phase == MonsterPhase.stoppedAtDiscovery03Boundary,
        "Маршрут зупиняється на межі Discovery 03");
  check(ctx.discovery03CalculationPatch02Verified &&
        ctx.discovery03TargetPatch02Verified,
        "Обидві мітки отримано з двох справжніх контекстів Patch 02");
  check(targetContext.status == MonsterStatus.patch02Only &&
        targetContext.phase == MonsterPhase.stoppedAtPatch02Boundary &&
        targetContext.branchTrace.size == 5 &&
        targetContext.metrics.size == 5 &&
        targetContext.metrics.get("patch02.calls", 0) == 1 &&
        !targetContext.metrics.contains("discovery03.calls"),
        "Окреме спостереження маршруту Patch 02 для цільового дня");
  check(targetContext.branchTrace[0] == "BOOTSTRAP_DISPATCH" &&
        targetContext.branchTrace[1] == "DISCOVERY_01_OLD_REMAINDER" &&
        targetContext.branchTrace[2] == "PATCH_01_LIFT_ZERO" &&
        targetContext.branchTrace[3] == "DISCOVERY_02_OLD_DAY_TAG" &&
        targetContext.branchTrace[4] == "PATCH_02_RESTORE_ODD_DAY_TAG" &&
        ctx.discovery03TargetTag == targetContext.patch02CorrectedOutput,
        "Трасування цільового дня є суто спостережним і відокремлене від обчислень");
  check(ctx.discovery03CalculationTag == expectedCalculationTag &&
        ctx.discovery03TargetTag == expectedTargetTag,
        "Мітки Patch 02 відповідають незалежному контракту");
  check(ctx.discovery03LegacyOutput == expectedLegacy &&
        ctx.discovery03LegacyOutput ==
          absoluteDifference(ctx.discovery03CalculationTag,
                             ctx.discovery03TargetTag),
        "oldDistance обчислено як модуль різниці міток");
  check(ctx.discovery02Input == calculationDay &&
        ctx.discovery02LegacyOutput == oldDayTag(calculationDay) &&
        ctx.patch02CorrectedOutput == expectedCalculationTag,
        "Маршрут обчислення зберігає сліди Discovery 02 і Patch 02");
  check(ctx.branchTrace.size == 6 &&
        ctx.branchTrace[0] == "BOOTSTRAP_DISPATCH" &&
        ctx.branchTrace[1] == "DISCOVERY_01_OLD_REMAINDER" &&
        ctx.branchTrace[2] == "PATCH_01_LIFT_ZERO" &&
        ctx.branchTrace[3] == "DISCOVERY_02_OLD_DAY_TAG" &&
        ctx.branchTrace[4] == "PATCH_02_RESTORE_ODD_DAY_TAG" &&
        ctx.branchTrace[5] == "DISCOVERY_03_OLD_DISTANCE",
        "Збережено попереднє трасування, додано тільки етап 6");
  check(ctx.metrics.get("bootstrap.calls", 0) == 1 &&
        ctx.metrics.get("discovery01.calls", 0) == 1 &&
        ctx.metrics.get("patch01.calls", 0) == 1 &&
        ctx.metrics.get("discovery02.calls", 0) == 1 &&
        ctx.metrics.get("patch02.calls", 0) == 1 &&
        ctx.metrics.get("discovery03.calls", 0) == 1 &&
        ctx.metrics.size == 6,
        "Ізольовані метрики дають один виклик на кожний шар");

  cases += 1;
  if ctx.discovery03LegacyOutput != chronological then
    divergences += 1;
  else
    controls += 1;

  writeln("CASE|", calculationDay, "|", targetDay, "|",
          ctx.discovery03LegacyOutput, "|", chronological);
}

proc pairDays(const ref calculationDay: bigint,
              const ref targetDay: bigint) {
  testPair(calculationDay, targetDay);
  testPair(targetDay, calculationDay);
}

proc main() {
  writeln("Stage 6 DISCOVERY03 — регресійна перевірка історичного обчислення відстані");
  testPreviousRoutes();

  const f = FOUNDATION_DAY;
  pairDays(f - 1, f);
  pairDays(f - 1, f + 1);
  pairDays(f, f + 2);
  pairDays(f - 2, f);
  pairDays(f, f + 1);
  pairDays(f, f);

  for exponent in [257, 300, 521] {
    const n = new bigint(1) << exponent;
    pairDays(f - n, f + n);
    pairDays(f - n, f - n + 1);
    pairDays(f + n, f + n + 1);
    pairDays(f - n, f - n);
    pairDays(f + n, f + n);
  }

  writeln("STAGE_06_COUNTS|cases=", cases,
          "|divergences=", divergences, "|controls=", controls);

  if failures != 0 then
    halt("STAGE_06_DISCOVERY_03_GATE_FAILED: кількість порушень інваріантів=" + failures:string);
  if cases != 42 || divergences != 26 || controls != 16 then
    halt("STAGE_06_DISCOVERY_03_GATE_FAILED: неочікувані лічильники диференціальної перевірки");

  writeln("STAGE_06_DISCOVERY_03_EXPECTED_RED=CONFIRMED");
  halt("DISCOVERY03_EXPECTED_RED: значення oldDistance для модулів міток Patch02 відрізняється від abs(t-c)+1 у 26/42 спрямованих випадках");
}
