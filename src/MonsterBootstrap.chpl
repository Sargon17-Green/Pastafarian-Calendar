module MonsterBootstrap {
  use BigInteger;
  use List;
  use Map;
  use LegacyRemainder;
  use Patch01Adapter;
  use LegacyDayTag;
  use Patch02Adapter;
  use LegacyDistance;
  use Patch03Adapter;
  use LegacyStoneMutation;
  use Patch04Adapter;
  use LegacyHiddenDrops;
  use Patch05Adapter;

  enum MonsterPhase {
    boot,
    validateInput,
    dispatch,
    stoppedAtBootstrapBoundary,
    discovery01LegacyRemainder,
    stoppedAtDiscovery01Boundary,
    patch01CorrectLegacyRemainder,
    stoppedAtPatch01Boundary,
    discovery02LegacyDayTag,
    stoppedAtDiscovery02Boundary,
    patch02CorrectLegacyDayTag,
    stoppedAtPatch02Boundary,
    discovery03LegacyDistance,
    stoppedAtDiscovery03Boundary,
    patch03CorrectLegacyDistance,
    stoppedAtPatch03Boundary,
    discovery04LegacyStoneMutation,
    stoppedAtDiscovery04Boundary,
    patch04SnapshotStoneMutation,
    stoppedAtPatch04Boundary,
    discovery05LegacyHiddenCoefficients,
    stoppedAtDiscovery05Boundary,
    patch05CorrectHiddenCoefficients,
    stoppedAtPatch05Boundary
  }

  enum MonsterStatus {
    fresh,
    active,
    bootstrapOnly,
    failed,
    discoveryOnly,
    patch01Only,
    discovery02Only,
    patch02Only,
    discovery03Only,
    patch03Only,
    discovery04Only,
    patch04Only,
    discovery05Only,
    patch05Only
  }

  record MonsterContext {
    var calculationDay: bigint;
    var targetDay: bigint;
    var phase: MonsterPhase = MonsterPhase.boot;
    var status: MonsterStatus = MonsterStatus.fresh;
    var retryBudget: int = 0;
    var recoveryDepth: int = 0;
    var branchTrace: list(string);
    var diagnostics: list(string);
    var metrics: map(string, int);
    var lastError: string;
    var discovery01Input: bigint;
    var discovery01LegacyOutput: bigint;
    var patch01CorrectedOutput: bigint;
    var discovery02Input: bigint;
    var discovery02LegacyOutput: bigint;
    var patch02CorrectedOutput: bigint;
    var discovery03CalculationTag: bigint;
    var discovery03TargetTag: bigint;
    var discovery03LegacyOutput: bigint;
    var discovery03CalculationPatch02Verified: bool = false;
    var discovery03TargetPatch02Verified: bool = false;
    var patch03CorrectedOutput: bigint;
    var discovery04StoneTable: [1..46] StoneState;
    var patch04StoneTable: [1..46] StoneState;
    var discovery05Counts: HiddenWorkCounts;
    var discovery05HiddenStorage: [1..7] bigint;
    var patch05HiddenStorage: [1..7] bigint;
  }

  record BaseValidationManager {
    proc validateInput(const ref ctx: MonsterContext): bool {
      return true;
    }
  }

  record BaseMetricsManager {
    proc ref bump(ref ctx: MonsterContext, key: string) {
      ctx.metrics.addOrReplace(key, ctx.metrics.get(key, 0) + 1);
    }
  }

  record BaseErrorWrapper {
    proc wrap(message: string): string {
      return "Помилка початкового каркаса: " + message;
    }
  }

  record BaseDispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.dispatch;
      ctx.branchTrace.pushBack("BOOTSTRAP_DISPATCH");
      ctx.status = MonsterStatus.bootstrapOnly;
      ctx.phase = MonsterPhase.stoppedAtBootstrapBoundary;
    }
  }

  proc makeBootstrapContext(const ref calculationDay: bigint,
                            const ref targetDay: bigint): MonsterContext {
    var ctx: MonsterContext;
    ctx.calculationDay = calculationDay;
    ctx.targetDay = targetDay;
    ctx.phase = MonsterPhase.validateInput;
    ctx.status = MonsterStatus.active;

    var validator: BaseValidationManager;
    var metrics: BaseMetricsManager;
    var dispatcher: BaseDispatcher;

    if !validator.validateInput(ctx) {
      ctx.status = MonsterStatus.failed;
      ctx.lastError = "Початкова перевірка вхідних даних не пройдена.";
      return ctx;
    }

    metrics.bump(ctx, "bootstrap.calls");
    dispatcher.dispatch(ctx);
    return ctx;
  }
  // Етап 2, відкриття 01: історичний дефект навмисно збережено.
  // Цей маршрут не обчислює й не підміняє канонічну календарну дату.
  record Discovery01Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext, const ref candidateValue: bigint) {
      ctx.phase = MonsterPhase.discovery01LegacyRemainder;
      ctx.discovery01Input = candidateValue;
      ctx.discovery01LegacyOutput = oldRemainder(candidateValue);
      ctx.branchTrace.pushBack("DISCOVERY_01_OLD_REMAINDER");
      ctx.status = MonsterStatus.discoveryOnly;
      ctx.phase = MonsterPhase.stoppedAtDiscovery01Boundary;
    }
  }

  proc makeDiscovery01Context(const ref calculationDay: bigint,
                              const ref targetDay: bigint,
                              const ref candidateValue: bigint): MonsterContext {
    var ctx = makeBootstrapContext(calculationDay, targetDay);
    if ctx.status != MonsterStatus.bootstrapOnly then return ctx;

    var metrics: BaseMetricsManager;
    var dispatcher: Discovery01Dispatcher;
    metrics.bump(ctx, "discovery01.calls");
    dispatcher.dispatch(ctx, candidateValue);
    return ctx;
  }

  // Етап 3, латка 01: історичний результат збережено.
  // Цей маршрут ще не обчислює п'ять нормативних компонентів дати.
  record Patch01Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.patch01CorrectLegacyRemainder;
      ctx.patch01CorrectedOutput = applyPatch01(ctx.discovery01LegacyOutput);
      ctx.branchTrace.pushBack("PATCH_01_LIFT_ZERO");
      ctx.status = MonsterStatus.patch01Only;
      ctx.phase = MonsterPhase.stoppedAtPatch01Boundary;
    }
  }

  proc makePatch01Context(const ref calculationDay: bigint,
                          const ref targetDay: bigint,
                          const ref candidateValue: bigint): MonsterContext {
    var ctx = makeDiscovery01Context(calculationDay, targetDay, candidateValue);
    if ctx.status != MonsterStatus.discoveryOnly then return ctx;

    var metrics: BaseMetricsManager;
    var dispatcher: Patch01Dispatcher;
    metrics.bump(ctx, "patch01.calls");
    dispatcher.dispatch(ctx);
    return ctx;
  }

  // Етап 4, відкриття 02: історична парність дня відносно дня заснування.
  // Помилка залишається відкритою; нормативний результат тут не обчислюється.
  record Discovery02Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext, const ref candidateDay: bigint) {
      ctx.phase = MonsterPhase.discovery02LegacyDayTag;
      ctx.discovery02Input = candidateDay;
      ctx.discovery02LegacyOutput = oldDayTag(candidateDay);
      ctx.branchTrace.pushBack("DISCOVERY_02_OLD_DAY_TAG");
      ctx.status = MonsterStatus.discovery02Only;
      ctx.phase = MonsterPhase.stoppedAtDiscovery02Boundary;
    }
  }

  proc makeDiscovery02Context(const ref calculationDay: bigint,
                              const ref targetDay: bigint,
                              const ref candidateDay: bigint): MonsterContext {
    var ctx = makePatch01Context(calculationDay, targetDay, candidateDay);
    if ctx.status != MonsterStatus.patch01Only then return ctx;

    var metrics: BaseMetricsManager;
    var dispatcher: Discovery02Dispatcher;
    metrics.bump(ctx, "discovery02.calls");
    dispatcher.dispatch(ctx, candidateDay);
    return ctx;
  }

  // Етап 5, латка 02: історичний Discovery 02 залишається недоторканим.
  // Обхідна латка не створює п’яти нормативних складників дати.
  record Patch02Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.patch02CorrectLegacyDayTag;
      ctx.patch02CorrectedOutput =
        applyPatch02(ctx.discovery02LegacyOutput, ctx.discovery02Input);
      ctx.branchTrace.pushBack("PATCH_02_RESTORE_ODD_DAY_TAG");
      ctx.status = MonsterStatus.patch02Only;
      ctx.phase = MonsterPhase.stoppedAtPatch02Boundary;
    }
  }

  proc makePatch02Context(const ref calculationDay: bigint,
                          const ref targetDay: bigint,
                          const ref candidateDay: bigint): MonsterContext {
    var ctx = makeDiscovery02Context(calculationDay, targetDay, candidateDay);
    if ctx.status != MonsterStatus.discovery02Only then return ctx;

    var metrics: BaseMetricsManager;
    var dispatcher: Patch02Dispatcher;
    metrics.bump(ctx, "patch02.calls");
    dispatcher.dispatch(ctx);
    return ctx;
  }

  // Етап 6, відкриття 03: помилкова відстань у координатах тегів.
  // Теги надходять із двох окремих реальних контекстів Patch 02.
  // Виправлення до хронологічної відстані належить лише Patch 03.
  record Discovery03Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext,
                      const ref calculationTag: bigint,
                      const ref targetTag: bigint) {
      ctx.phase = MonsterPhase.discovery03LegacyDistance;
      ctx.discovery03CalculationTag = calculationTag;
      ctx.discovery03TargetTag = targetTag;
      ctx.discovery03LegacyOutput = oldDistance(calculationTag, targetTag);
      ctx.branchTrace.pushBack("DISCOVERY_03_OLD_DISTANCE");
      ctx.status = MonsterStatus.discovery03Only;
      ctx.phase = MonsterPhase.stoppedAtDiscovery03Boundary;
    }
  }

  proc makeDiscovery03Context(const ref calculationDay: bigint,
                              const ref targetDay: bigint): MonsterContext {
    var calculationContext =
      makePatch02Context(calculationDay, targetDay, calculationDay);
    if calculationContext.status != MonsterStatus.patch02Only ||
       calculationContext.phase != MonsterPhase.stoppedAtPatch02Boundary {
      calculationContext.status = MonsterStatus.failed;
      calculationContext.lastError =
        "Stage 6 did not receive a valid calculation-day Patch 02 context.";
      return calculationContext;
    }

    var targetContext = makePatch02Context(calculationDay, targetDay, targetDay);
    if targetContext.status != MonsterStatus.patch02Only ||
       targetContext.phase != MonsterPhase.stoppedAtPatch02Boundary {
      calculationContext.status = MonsterStatus.failed;
      calculationContext.lastError =
        "Stage 6 did not receive a valid target-day Patch 02 context.";
      return calculationContext;
    }

    const calculationTag = calculationContext.patch02CorrectedOutput;
    const targetTag = targetContext.patch02CorrectedOutput;

    var metrics: BaseMetricsManager;
    var dispatcher: Discovery03Dispatcher;
    metrics.bump(calculationContext, "discovery03.calls");
    dispatcher.dispatch(calculationContext, calculationTag, targetTag);
    calculationContext.discovery03CalculationPatch02Verified = true;
    calculationContext.discovery03TargetPatch02Verified = true;
    return calculationContext;
  }

  // Етап 7: окрема латка, історичний результат залишається у контексті.
  record Patch03Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.patch03CorrectLegacyDistance;
      ctx.patch03CorrectedOutput = applyPatch03(ctx.discovery03LegacyOutput,
                                               ctx.calculationDay, ctx.targetDay);
      ctx.branchTrace.pushBack("PATCH_03_CHRONOLOGICAL_DISTANCE");
      ctx.status = MonsterStatus.patch03Only;
      ctx.phase = MonsterPhase.stoppedAtPatch03Boundary;
    }
  }

  proc makePatch03Context(const ref calculationDay: bigint,
                          const ref targetDay: bigint): MonsterContext {
    var ctx = makeDiscovery03Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.discovery03Only ||
       ctx.phase != MonsterPhase.stoppedAtDiscovery03Boundary then return ctx;
    var metrics: BaseMetricsManager;
    var dispatcher: Patch03Dispatcher;
    metrics.bump(ctx, "patch03.calls");
    dispatcher.dispatch(ctx);
    return ctx;
  }

  // Етап 8, відкриття 04: реальний builder проходить через legacy in-place mutator.
  // Snapshot correction belongs only to Stage 9 / Patch 04.
  record Discovery04Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.discovery04LegacyStoneMutation;
      ctx.discovery04StoneTable = getStoneTableThroughLegacyBuilder();
      ctx.branchTrace.pushBack("DISCOVERY_04_MUTATE_STONES_IN_PLACE");
      ctx.status = MonsterStatus.discovery04Only;
      ctx.phase = MonsterPhase.stoppedAtDiscovery04Boundary;
    }
  }

  proc makeDiscovery04Context(const ref calculationDay: bigint,
                              const ref targetDay: bigint): MonsterContext {
    var ctx = makePatch03Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.patch03Only ||
       ctx.phase != MonsterPhase.stoppedAtPatch03Boundary {
      ctx.status = MonsterStatus.failed;
      ctx.lastError =
        "Stage 8 did not receive a valid Patch 03 context.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    var dispatcher: Discovery04Dispatcher;
    metrics.bump(ctx, "discovery04.calls");
    dispatcher.dispatch(ctx);
    return ctx;
  }

  // Етап 9, латка 04: snapshot виправляє результат, не змінюючи Stage 8.
  // Історичний builder і його послідовна мутація залишаються доступними окремо.
  record Patch04Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.patch04SnapshotStoneMutation;
      ctx.patch04StoneTable = getStoneTableThroughPatch04Builder();
      ctx.branchTrace.pushBack("PATCH_04_SNAPSHOT_STONE_MUTATION");
      ctx.status = MonsterStatus.patch04Only;
      ctx.phase = MonsterPhase.stoppedAtPatch04Boundary;
    }
  }

  proc makePatch04Context(const ref calculationDay: bigint,
                          const ref targetDay: bigint): MonsterContext {
    var ctx = makeDiscovery04Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.discovery04Only ||
       ctx.phase != MonsterPhase.stoppedAtDiscovery04Boundary {
      ctx.status = MonsterStatus.failed;
      ctx.lastError =
        "Stage 9 did not receive a valid Discovery 04 context.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    var dispatcher: Patch04Dispatcher;
    metrics.bump(ctx, "patch04.calls");
    dispatcher.dispatch(ctx);
    return ctx;
  }


  // Етап 10, Discovery 05: таблиця коефіцієнтів прихованих крапель
  // читається без перекладача near/far; виправлення належить лише Patch 05.
  record Discovery05Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.discovery05LegacyHiddenCoefficients;

      var counts: HiddenWorkCounts;
      counts.action = ctx.discovery03CalculationTag;
      counts.target = ctx.discovery03TargetTag;
      counts.distance = ctx.patch03CorrectedOutput;
      counts.connection = counts.action + counts.target;
      if ctx.targetDay < ctx.calculationDay then
        counts.direction = 1;
      else if ctx.targetDay == ctx.calculationDay then
        counts.direction = 2;
      else
        counts.direction = 3;

      ctx.discovery05Counts = counts;
      ctx.discovery05HiddenStorage =
        buildHiddenDropsWithLegacyReversedCoefficients(counts,
                                                       ctx.patch04StoneTable);
      ctx.branchTrace.pushBack("DISCOVERY_05_REVERSED_HIDDEN_COEFFICIENTS");
      ctx.status = MonsterStatus.discovery05Only;
      ctx.phase = MonsterPhase.stoppedAtDiscovery05Boundary;
    }
  }

  proc makeDiscovery05Context(const ref calculationDay: bigint,
                              const ref targetDay: bigint): MonsterContext {
    var ctx = makePatch04Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.patch04Only ||
       ctx.phase != MonsterPhase.stoppedAtPatch04Boundary {
      ctx.status = MonsterStatus.failed;
      ctx.lastError =
        "Stage 10 did not receive a valid Patch 04 context.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    var dispatcher: Discovery05Dispatcher;
    metrics.bump(ctx, "discovery05.calls");
    dispatcher.dispatch(ctx);
    return ctx;
  }


  // Етап 11, Patch 05: виправний near/far-перекладач читає рядок 8-k.
  // Discovery 05 лишається незмінним і доступним як історичний scar.
  record Patch05Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.patch05CorrectHiddenCoefficients;
      ctx.patch05HiddenStorage =
        buildHiddenWithBackwardStorage(ctx.discovery05Counts,
                                       ctx.patch04StoneTable);
      ctx.branchTrace.pushBack("PATCH_05_HIDDEN_COEFFICIENT_INDEX_TRANSLATION");
      ctx.status = MonsterStatus.patch05Only;
      ctx.phase = MonsterPhase.stoppedAtPatch05Boundary;
    }
  }

  proc makePatch05Context(const ref calculationDay: bigint,
                          const ref targetDay: bigint): MonsterContext {
    var ctx = makeDiscovery05Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.discovery05Only ||
       ctx.phase != MonsterPhase.stoppedAtDiscovery05Boundary {
      ctx.status = MonsterStatus.failed;
      ctx.lastError =
        "Stage 11 did not receive a valid Discovery 05 context.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    var dispatcher: Patch05Dispatcher;
    metrics.bump(ctx, "patch05.calls");
    dispatcher.dispatch(ctx);
    return ctx;
  }

}
