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
  use LegacyPrior;
  use Patch06Adapter;
  use LegacyVisibleDrop;
  use Patch07Adapter;
  use LegacyPermutationOrder;
  use Patch08Adapter;
  use LegacyBowlPours;
  use Patch09BowlAlias;
  use LegacyBowlStir;
  use Patch10SnapshotBowlUpdate;
  use LegacyPostStir12;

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
    stoppedAtPatch05Boundary,
    discovery06VisibleOnlyHistory,
    stoppedAtDiscovery06Boundary,
    patch06MapNonpositiveHistoryToHidden,
    stoppedAtPatch06Boundary,
    discovery07LegacyGrindIndexing,
    stoppedAtDiscovery07Boundary,
    patch07SentinelVisibleGrind,
    stoppedAtPatch07Boundary,
    discovery08LegacyPermutationUnrank0,
    stoppedAtDiscovery08Boundary,
    patch08NormalizeOneBasedRank,
    stoppedAtPatch08Boundary,
    discovery09FixedBowlPours,
    stoppedAtDiscovery09Boundary,
    patch09PositionToBowlAlias,
    stoppedAtPatch09Boundary,
    discovery10InPlaceBowlStir,
    stoppedAtDiscovery10Boundary,
    patch10SnapshotBowlUpdate,
    stoppedAtPatch10Boundary,
    discovery11Order46Overwritten,
    stoppedAtDiscovery11Boundary,
    discovery11PreparedBeforePostStir,
    stoppedAtDiscovery11PreparedBoundary,
    patch11LatchOrder46,
    stoppedAtPatch11Boundary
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
    patch05Only,
    discovery06Only,
    patch06Only,
    discovery07Only,
    patch07Only,
    discovery08Only,
    patch08Only,
    discovery09Only,
    patch09Only,
    discovery10Only,
    patch10Only,
    discovery11Only,
    discovery11Prepared,
    patch11Only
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
    var legacyPriorI: int = 0;
    var legacyPriorBack: int = 0;
    var legacyPriorSlot: int = 0;
    var legacyPriorHasValue: bool = false;
    var legacyPriorValue: bigint;
    var legacyPriorProbeI: int = 0;
    var legacyPriorProbeBack: int = 0;
    var legacyPriorProbeSlot: int = 0;
    var legacyPriorProbeHasValue: bool = false;
    var legacyPriorProbeValue: bigint;
    var legacyPriorInvocationCount: int = 0;
    var discovery06ProductionProbeSlot: int = 0;
    var discovery06ProductionProbeCalls: int = 0;
    var discovery06ExpectedRedCount: int = 0;
    var discovery06MatchCount: int = 0;
    var discovery06MissingI: [1..3] int;
    var discovery06MissingBacks: [1..3] int;
    var discovery06MissingSlots: [1..3] int;
    var discovery06MissingHasValue: [1..3] bool;
    var discovery06MissingValues: [1..3] bigint;
    var discovery06DropStore: [1..46] bigint;
    var patch06MappedValues: [1..7] bigint;
    var patch06MappedSlots: [1..7] int;
    var patch06MappedHiddenIndexes: [1..7] int;
    var patch06MappedSourceKinds: [1..7] int;
    var patch06MappedHasValue: [1..7] bool;
    var patch06PositiveProbeSlot: int = 0;
    var patch06PositiveProbeValue: bigint;
    var patch06PositiveProbeHasValue: bool = false;
    var patch06PositiveProbeSourceKind: int = 0;
    var patch06HiddenMappingCount: int = 0;
    var patch06PositiveReadCount: int = 0;
    var discovery07InputIndex: int = 0;
    var discovery07VisibleDropHasValue: bool = false;
    var discovery07GrindsCompleted: int = 0;
    var discovery07MissingGrindIndex: int = 0;
    var discovery07BaseValue: bigint;
    var discovery07PartialValue: bigint;
    var discovery07GrindValues: [1..10] bigint;
    var patch07InputIndex: int = 0;
    var patch07VisibleDropHasValue: bool = false;
    var patch07GrindsCompleted: int = 0;
    var patch07BaseValue: bigint;
    var patch07Value: bigint;
    var patch07GrindValues: [1..11] bigint;
    var discovery08DropValue: bigint;
    var discovery08RawRank0: bigint;
    var discovery08HasOrder: bool = false;
    var discovery08OutOfRange: bool = false;
    var discovery08Order: [1..6] int;
    var patch08DropValue: bigint;
    var patch08OneBasedOrderNumber: bigint;
    var patch08LegacyRank0: bigint;
    var patch08HasOrder: bool = false;
    var patch08OutOfRange: bool = false;
    var patch08Order: [1..6] int;
    var discovery09OldBowls: [1..6] bigint;
    var discovery09Pours: [1..6] bigint;
    var patch09BowlAlias: [1..6] int;
    var patch09Pours: [1..6] bigint;
    var discovery10WorkingBowls: [1..6] bigint;
    var patch10PatchedBowls: [1..6] bigint;
    var discovery11VisibleDrops: [1..46] bigint;
    var discovery11PrePostStirBowls: [1..6] bigint;
    var discovery11OrderAtDrop46: [1..6] int;
    var discovery11OverwrittenOrder: [1..6] int;
    var discovery11QueryOrder: [1..6] int;
    var discovery11PostStirSavedSums: [1..12] bigint;
    var discovery11PostStirOrderNumbers: [1..12] bigint;
    var discovery11PostStirOrders: [1..12, 1..6] int;
    var discovery11FinalBowls: [1..6] bigint;
    var discovery11Drop46Value: bigint;
    var discovery11Drop46Rank0: bigint;
    var discovery11VisibleDropCount: int = 0;
    var discovery11PostStirCount: int = 0;
    var discovery11SuccessorMismatchCount: int = 0;
    var discovery11SuccessorControlCount: int = 0;
    var patch11OrderAt46Latch: [1..6] int;
    var patch11PostStirFinalOrder: [1..6] int;
    var patch11QueryOrder: [1..6] int;
    var patch11PostStirSavedSums: [1..12] bigint;
    var patch11PostStirOrderNumbers: [1..12] bigint;
    var patch11PostStirOrders: [1..12, 1..6] int;
    var patch11FinalBowls: [1..6] bigint;
    var patch11LatchWriteCount: int = 0;
    var patch11PostStirCount: int = 0;
    var patch11SuccessorCorrectCount: int = 0;
    var patch11SuccessorMismatchCount: int = 0;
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

  // Етап 5, латка 02. Історичний маршрут відкриття 02 збережено без змін.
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
  // Теги надходять із двох окремих контекстів латки 02.
  // Хронологічну відстань відновлює лише латка 03.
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
        "Етап 6 не отримав коректного контексту латки 02 для дня розрахунку.";
      return calculationContext;
    }

    var targetContext = makePatch02Context(calculationDay, targetDay, targetDay);
    if targetContext.status != MonsterStatus.patch02Only ||
       targetContext.phase != MonsterPhase.stoppedAtPatch02Boundary {
      calculationContext.status = MonsterStatus.failed;
      calculationContext.lastError =
        "Етап 6 не отримав коректного контексту латки 02 для цільового дня.";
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

  // На етапі 8 під час побудови таблиці старий алгоритм змінює камені на місці.
  // Виправлення за знімком попереднього стану належить лише латці 04 на етапі 9.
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
        "Етап 8 не отримав коректного контексту латки 03.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    var dispatcher: Discovery04Dispatcher;
    metrics.bump(ctx, "discovery04.calls");
    dispatcher.dispatch(ctx);
    return ctx;
  }

  // На етапі 9 латка 04 виправляє результат за знімком, зберігаючи код етапу 8.
  // Історичний спосіб побудови з послідовними змінами залишається доступним окремо.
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
        "Етап 9 не отримав коректного контексту відкриття 04.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    var dispatcher: Patch04Dispatcher;
    metrics.bump(ctx, "patch04.calls");
    dispatcher.dispatch(ctx);
    return ctx;
  }


  // На етапі 10 відкриття 05 показує, як алгоритм читає таблицю коефіцієнтів
  // прихованих крапель без перерахунку індексів за віддаленістю. Це виправляє лише латка 05.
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
        "Етап 10 не отримав коректного контексту латки 04.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    var dispatcher: Discovery05Dispatcher;
    metrics.bump(ctx, "discovery05.calls");
    dispatcher.dispatch(ctx);
    return ctx;
  }


  // На етапі 11 латка 05 перераховує індекс за віддаленістю й читає рядок 8-k.
  // Історичний маршрут відкриття 05 збережено без змін.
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
        "Етап 11 не отримав коректного контексту відкриття 05.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    var dispatcher: Patch05Dispatcher;
    metrics.bump(ctx, "patch05.calls");
    dispatcher.dispatch(ctx);
    return ctx;
  }


  // На етапі 12 у відкритті 06 старий алгоритм читає лише видимі краплі з dropStore.
  // Цей етап не обчислює hiddenK і не передбачає резервного шляху.
  record Discovery06Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.discovery06VisibleOnlyHistory;

      var dropStore: [1..46] bigint;
      for i in 1..46 do dropStore[i] = 0;

      // Єдина перевірка у виробничому коді має допустимі параметри i=2, back=1, slot=1.
      // Для перевірки в комірці 1 збережено виправлене латкою 05 значення першої прихованої краплі.
      dropStore[1] = hiddenByNearness(ctx.patch05HiddenStorage, 1);
      ctx.discovery06DropStore = dropStore;
      const probe = legacyPrior(dropStore, 2, 1);
      ctx.legacyPriorProbeI = 2;
      ctx.legacyPriorProbeBack = 1;
      ctx.legacyPriorProbeSlot = probe.slot;
      ctx.legacyPriorProbeHasValue = probe.hasValue;
      ctx.legacyPriorProbeValue = probe.value;
      ctx.discovery06ProductionProbeSlot = probe.slot;
      ctx.discovery06ProductionProbeCalls = 1;
      ctx.legacyPriorInvocationCount += 1;

      var metrics: BaseMetricsManager;
      metrics.bump(ctx, "discovery06.productionProbe.calls");
      metrics.bump(ctx, "legacyPrior.calls");

      const missingBacks: [1..3] int = [1, 3, 7];
      for caseNumber in 1..3 {
        const back = missingBacks[caseNumber];
        const result = legacyPrior(dropStore, 1, back);
        ctx.discovery06MissingI[caseNumber] = 1;
        ctx.discovery06MissingBacks[caseNumber] = back;
        ctx.discovery06MissingSlots[caseNumber] = result.slot;
        ctx.discovery06MissingHasValue[caseNumber] = result.hasValue;
        ctx.discovery06MissingValues[caseNumber] = result.value;

        ctx.legacyPriorI = 1;
        ctx.legacyPriorBack = back;
        ctx.legacyPriorSlot = result.slot;
        ctx.legacyPriorHasValue = result.hasValue;
        ctx.legacyPriorValue = result.value;
        ctx.legacyPriorInvocationCount += 1;
        metrics.bump(ctx, "legacyPrior.calls");

        if result.hasValue then
          ctx.discovery06MatchCount += 1;
        else
          ctx.discovery06ExpectedRedCount += 1;
      }

      ctx.branchTrace.pushBack("DISCOVERY_06_VISIBLE_ONLY_LEGACY_PRIOR");
      ctx.status = MonsterStatus.discovery06Only;
      ctx.phase = MonsterPhase.stoppedAtDiscovery06Boundary;
    }
  }

  proc makeDiscovery06Context(const ref calculationDay: bigint,
                              const ref targetDay: bigint): MonsterContext {
    var ctx = makePatch05Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.patch05Only ||
       ctx.phase != MonsterPhase.stoppedAtPatch05Boundary {
      ctx.status = MonsterStatus.failed;
      ctx.lastError =
        "Етап 12 не отримав коректного контексту латки 05.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    var dispatcher: Discovery06Dispatcher;
    metrics.bump(ctx, "discovery06.calls");
    dispatcher.dispatch(ctx);
    return ctx;
  }


  record Patch06Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.patch06MapNonpositiveHistoryToHidden;
      var metrics: BaseMetricsManager;

      for k in 1..7 {
        const result = priorPatch(ctx.discovery06DropStore,
                                  ctx.patch05HiddenStorage,
                                  1, k);
        ctx.patch06MappedValues[k] = result.value;
        ctx.patch06MappedSlots[k] = result.slot;
        ctx.patch06MappedHiddenIndexes[k] = result.hiddenIndex;
        ctx.patch06MappedSourceKinds[k] = result.sourceKind;
        ctx.patch06MappedHasValue[k] = result.hasValue;
        if result.hasValue && result.sourceKind == 2 then
          ctx.patch06HiddenMappingCount += 1;
        metrics.bump(ctx, "priorPatch.calls");
      }

      const positive = priorPatch(ctx.discovery06DropStore,
                                  ctx.patch05HiddenStorage,
                                  2, 1);
      ctx.patch06PositiveProbeSlot = positive.slot;
      ctx.patch06PositiveProbeValue = positive.value;
      ctx.patch06PositiveProbeHasValue = positive.hasValue;
      ctx.patch06PositiveProbeSourceKind = positive.sourceKind;
      if positive.hasValue && positive.sourceKind == 1 then
        ctx.patch06PositiveReadCount = 1;

      ctx.legacyPriorInvocationCount += 1;
      metrics.bump(ctx, "priorPatch.calls");
      metrics.bump(ctx, "legacyPrior.calls");

      ctx.branchTrace.pushBack("PATCH_06_MAP_NONPOSITIVE_PRIORS_TO_HIDDEN");
      ctx.status = MonsterStatus.patch06Only;
      ctx.phase = MonsterPhase.stoppedAtPatch06Boundary;
    }
  }

  proc makePatch06Context(const ref calculationDay: bigint,
                          const ref targetDay: bigint): MonsterContext {
    var ctx = makeDiscovery06Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.discovery06Only ||
       ctx.phase != MonsterPhase.stoppedAtDiscovery06Boundary {
      ctx.status = MonsterStatus.failed;
      ctx.lastError =
        "Етап 13 не отримав коректного контексту відкриття 06.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    var dispatcher: Patch06Dispatcher;
    metrics.bump(ctx, "patch06.calls");
    dispatcher.dispatch(ctx);
    return ctx;
  }


  // На етапі 14 у відкритті 07 збережено історичну пряму індексацію кроків помелу.
  record Discovery07Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.discovery07LegacyGrindIndexing;
      const result = legacyVisibleDrop(ctx.discovery06DropStore,
                                       ctx.patch05HiddenStorage,
                                       ctx.discovery05Counts,
                                       ctx.patch04StoneTable,
                                       1);
      ctx.discovery07InputIndex = result.inputIndex;
      ctx.discovery07VisibleDropHasValue = result.hasValue;
      ctx.discovery07GrindsCompleted = result.grindsCompleted;
      ctx.discovery07MissingGrindIndex = result.missingGrindIndex;
      ctx.discovery07BaseValue = result.baseValue;
      ctx.discovery07PartialValue = result.partialValue;
      for grind in 1..10 do
        ctx.discovery07GrindValues[grind] = result.grindValues[grind];

      var metrics: BaseMetricsManager;
      metrics.bump(ctx, "legacyVisibleDrop.calls");
      ctx.branchTrace.pushBack("DISCOVERY_07_LEGACY_GRIND_INDEXING");
      ctx.status = MonsterStatus.discovery07Only;
      ctx.phase = MonsterPhase.stoppedAtDiscovery07Boundary;
    }
  }

  proc makeDiscovery07Context(const ref calculationDay: bigint,
                              const ref targetDay: bigint): MonsterContext {
    var ctx = makePatch06Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.patch06Only ||
       ctx.phase != MonsterPhase.stoppedAtPatch06Boundary {
      ctx.status = MonsterStatus.failed;
      ctx.lastError =
        "Етап 14 не отримав коректного контексту латки 06.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    metrics.bump(ctx, "discovery07.calls");
    var dispatcher: Discovery07Dispatcher;
    dispatcher.dispatch(ctx);
    return ctx;
  }


  // На етапі 15 латка 07 додає сторожовий елемент з індексом нуль
  // і зберігає історичні прямі індекси кроків помелу 1..11.
  record Patch07Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.patch07SentinelVisibleGrind;
      const result = patchedVisibleDrop(ctx.discovery06DropStore,
                                        ctx.patch05HiddenStorage,
                                        ctx.discovery05Counts,
                                        ctx.patch04StoneTable,
                                        1);
      ctx.patch07InputIndex = result.inputIndex;
      ctx.patch07VisibleDropHasValue = result.hasValue;
      ctx.patch07GrindsCompleted = result.grindsCompleted;
      ctx.patch07BaseValue = result.baseValue;
      ctx.patch07Value = result.value;
      for grind in 1..11 do
        ctx.patch07GrindValues[grind] = result.grindValues[grind];

      var metrics: BaseMetricsManager;
      metrics.bump(ctx, "patch07VisibleDrop.calls");
      ctx.branchTrace.pushBack("PATCH_07_SENTINEL_GRIND_TABLE");
      ctx.status = MonsterStatus.patch07Only;
      ctx.phase = MonsterPhase.stoppedAtPatch07Boundary;
    }
  }

  proc makePatch07Context(const ref calculationDay: bigint,
                          const ref targetDay: bigint): MonsterContext {
    var ctx = makeDiscovery07Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.discovery07Only ||
       ctx.phase != MonsterPhase.stoppedAtDiscovery07Boundary {
      ctx.status = MonsterStatus.failed;
      ctx.lastError =
        "Етап 15 не отримав коректного контексту відкриття 07.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    metrics.bump(ctx, "patch07.calls");
    var dispatcher: Patch07Dispatcher;
    dispatcher.dispatch(ctx);
    return ctx;
  }


  // На етапі 16 у відкритті 08 збережено початковий ранг із відліком від нуля.
  record Discovery08Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.discovery08LegacyPermutationUnrank0;
      const result = legacyOrderFromDrop(ctx.patch07Value);
      ctx.discovery08DropValue = ctx.patch07Value;
      ctx.discovery08RawRank0 = result.rank0;
      ctx.discovery08HasOrder = result.hasOrder;
      ctx.discovery08OutOfRange = result.outOfRange;
      ctx.discovery08Order = result.order;

      var metrics: BaseMetricsManager;
      metrics.bump(ctx, "legacyPermutationUnrank0.calls");
      ctx.branchTrace.pushBack("DISCOVERY_08_RAW_DROP_MINUS_ONE_RANK");
      ctx.status = MonsterStatus.discovery08Only;
      ctx.phase = MonsterPhase.stoppedAtDiscovery08Boundary;
    }
  }

  proc makeDiscovery08Context(const ref calculationDay: bigint,
                              const ref targetDay: bigint): MonsterContext {
    var ctx = makePatch07Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.patch07Only ||
       ctx.phase != MonsterPhase.stoppedAtPatch07Boundary {
      ctx.status = MonsterStatus.failed;
      ctx.lastError =
        "Етап 16 не отримав коректного контексту латки 07.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    metrics.bump(ctx, "discovery08.calls");
    var dispatcher: Discovery08Dispatcher;
    dispatcher.dispatch(ctx);
    return ctx;
  }


  record Patch08Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.patch08NormalizeOneBasedRank;
      const result = patchedOrderFromDrop(ctx.discovery08DropValue);
      ctx.patch08DropValue = result.dropValue;
      ctx.patch08OneBasedOrderNumber = result.oneBasedOrderNumber;
      ctx.patch08LegacyRank0 = result.legacyRank0;
      ctx.patch08HasOrder = result.hasOrder;
      ctx.patch08OutOfRange = result.outOfRange;
      ctx.patch08Order = result.order;
      var metrics: BaseMetricsManager;
      metrics.bump(ctx, "patch08PermutationOrder.calls");
      ctx.branchTrace.pushBack("PATCH_08_ONE_BASED_RANK_NORMALIZATION");
      ctx.status = MonsterStatus.patch08Only;
      ctx.phase = MonsterPhase.stoppedAtPatch08Boundary;
    }
  }

  proc makePatch08Context(const ref calculationDay: bigint,
                          const ref targetDay: bigint): MonsterContext {
    var ctx = makeDiscovery08Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.discovery08Only ||
       !ctx.discovery08OutOfRange || ctx.discovery08HasOrder {
      ctx.status = MonsterStatus.failed;
      ctx.lastError = "Латка 08 не отримала очікуваного результату відкриття 08 для початкового рангу.";
      return ctx;
    }
    var metrics: BaseMetricsManager;
    metrics.bump(ctx, "patch08.calls");
    var dispatcher: Patch08Dispatcher;
    dispatcher.dispatch(ctx);
    return ctx;
  }


  // Етап 18: старий читач приймає позицію за постійний номер чаші.
  record Discovery09Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.discovery09FixedBowlPours;
      ctx.discovery09OldBowls = initialBowlsThroughOldFactory(ctx.discovery05Counts);
      const reader: FixedBowlReader;
      const i = ctx.patch07InputIndex;
      ctx.discovery09Pours = legacyPours(i, ctx.patch08DropValue, ctx.patch04StoneTable[i],
                                         ctx.discovery09OldBowls, reader);
      var metrics: BaseMetricsManager;
      metrics.bump(ctx, "legacyFixedBowlPours.calls");
      ctx.branchTrace.pushBack("DISCOVERY_09_FIXED_BOWL_POURS");
      ctx.status = MonsterStatus.discovery09Only;
      ctx.phase = MonsterPhase.stoppedAtDiscovery09Boundary;
    }
  }

  proc makeDiscovery09Context(const ref calculationDay: bigint,
                              const ref targetDay: bigint): MonsterContext {
    var ctx = makePatch08Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.patch08Only ||
       ctx.phase != MonsterPhase.stoppedAtPatch08Boundary ||
       !ctx.patch08HasOrder || ctx.patch08OutOfRange ||
       ctx.patch08LegacyRank0 < 0 || ctx.patch08LegacyRank0 > 719 {
      ctx.status = MonsterStatus.failed;
      ctx.lastError = "Етап 18 не отримав коректного контексту латки 08.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    metrics.bump(ctx, "discovery09.calls");
    var dispatcher: Discovery09Dispatcher;
    dispatcher.dispatch(ctx);
    return ctx;
  }



  // На етапі 19 латка 09 зіставляє старі позиції з номерами чаш у канонічному порядку.
  record Patch09Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.patch09PositionToBowlAlias;
      ctx.patch09BowlAlias = installOrderAliases(ctx.patch08Order);
      ctx.patch09Pours = patchedPours(ctx.patch07InputIndex, ctx.patch08DropValue,
                                      ctx.patch04StoneTable[ctx.patch07InputIndex],
                                      ctx.discovery09OldBowls, ctx.patch09BowlAlias);
      var metrics: BaseMetricsManager;
      metrics.bump(ctx, "bowlAlias.calls");
      ctx.branchTrace.pushBack("PATCH_09_POSITION_TO_BOWL_ALIAS");
      ctx.status = MonsterStatus.patch09Only;
      ctx.phase = MonsterPhase.stoppedAtPatch09Boundary;
    }
  }

  proc makePatch09Context(const ref calculationDay: bigint,
                          const ref targetDay: bigint): MonsterContext {
    var ctx = makeDiscovery09Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.discovery09Only ||
       ctx.phase != MonsterPhase.stoppedAtDiscovery09Boundary ||
       !ctx.patch08HasOrder || ctx.patch08OutOfRange ||
       ctx.patch08LegacyRank0 < 0 || ctx.patch08LegacyRank0 > 719 ||
       ctx.patch07InputIndex != 1 {
      ctx.status = MonsterStatus.failed;
      ctx.lastError = "Етап 19 не отримав прийнятого на етапі 18 контексту першої краплі.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    metrics.bump(ctx, "patch09.calls");
    var dispatcher: Patch09Dispatcher;
    dispatcher.dispatch(ctx);
    return ctx;
  }

  // На етапі 20 обчислення навмисно використовує вже оновлені значення робочих чаш.
  record Discovery10Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.discovery10InPlaceBowlStir;
      ctx.discovery10WorkingBowls = ctx.discovery09OldBowls;
      legacyInPlaceBowlUpdateWrong(ctx.patch07InputIndex, ctx.patch08DropValue,
                                  ctx.patch04StoneTable[ctx.patch07InputIndex],
                                  ctx.patch08Order, ctx.patch09Pours,
                                  ctx.discovery10WorkingBowls);
      var metrics: BaseMetricsManager;
      metrics.bump(ctx, "inPlaceBowlUpdate.calls");
      ctx.branchTrace.pushBack("DISCOVERY_10_IN_PLACE_BOWL_UPDATE");
      ctx.status = MonsterStatus.discovery10Only;
      ctx.phase = MonsterPhase.stoppedAtDiscovery10Boundary;
    }
  }

  proc makeDiscovery10Context(const ref calculationDay: bigint,
                              const ref targetDay: bigint): MonsterContext {
    var ctx = makePatch09Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.patch09Only ||
       ctx.phase != MonsterPhase.stoppedAtPatch09Boundary then return ctx;
    var metrics: BaseMetricsManager;
    metrics.bump(ctx, "discovery10.calls");
    var dispatcher: Discovery10Dispatcher;
    dispatcher.dispatch(ctx);
    return ctx;
  }

  record Patch10Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.patch10SnapshotBowlUpdate;
      ctx.patch10PatchedBowls = ctx.discovery09OldBowls;
      legacySnapshotBowlUpdatePatched(ctx.patch07InputIndex, ctx.patch08DropValue,
                                      ctx.patch04StoneTable[ctx.patch07InputIndex],
                                      ctx.patch08Order, ctx.patch09Pours,
                                      ctx.patch10PatchedBowls);
      var metrics: BaseMetricsManager;
      metrics.bump(ctx, "patch10.calls");
      metrics.bump(ctx, "snapshotBowlUpdate.calls");
      ctx.branchTrace.pushBack("PATCH_10_SNAPSHOT_BOWL_UPDATE");
      ctx.status = MonsterStatus.patch10Only;
      ctx.phase = MonsterPhase.stoppedAtPatch10Boundary;
    }
  }

  proc makePatch10Context(const ref calculationDay: bigint,
                          const ref targetDay: bigint): MonsterContext {
    var ctx = makeDiscovery10Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.discovery10Only ||
       ctx.phase != MonsterPhase.stoppedAtDiscovery10Boundary then return ctx;
    var dispatcher: Patch10Dispatcher;
    dispatcher.dispatch(ctx);
    return ctx;
  }

  proc discovery11NextInOrder(const ref order: [1..6] int, queriedId: int): int {
    for position in 1..6 {
      if order[position] == queriedId {
        var nextPosition = position + 1;
        if nextPosition > 6 then nextPosition = 1;
        return order[nextPosition];
      }
    }
    return 0;
  }

  record Discovery11PreparationDispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.discovery11PreparedBeforePostStir;

      if !ctx.patch07VisibleDropHasValue || ctx.patch07GrindsCompleted != 11 {
        ctx.status = MonsterStatus.failed;
        ctx.lastError = "Відкриття 11 не отримало прийнятого значення першої видимої краплі.";
        return;
      }

      var visibleStore: [1..46] bigint;
      visibleStore[1] = ctx.patch07Value;
      ctx.discovery11VisibleDrops[1] = ctx.patch07Value;
      var bowls = ctx.patch10PatchedBowls;
      var metrics: BaseMetricsManager;
      metrics.bump(ctx, "discovery11.visibleDrop.calls");
      metrics.bump(ctx, "discovery11.permutation.calls");
      metrics.bump(ctx, "discovery11.bowlUpdate.calls");

      for i in 2..46 {
        const dropResult = patchedVisibleDrop(visibleStore, ctx.patch05HiddenStorage,
                                              ctx.discovery05Counts, ctx.patch04StoneTable, i);
        if !dropResult.hasValue || dropResult.grindsCompleted != 11 {
          ctx.status = MonsterStatus.failed;
          ctx.lastError = "Під час відкриття 11 обчислення видимих крапель не завершило всі 11 кроків помелу.";
          return;
        }
        visibleStore[i] = dropResult.value;
        ctx.discovery11VisibleDrops[i] = dropResult.value;

        const orderResult = patchedOrderFromDrop(dropResult.value);
        if !orderResult.hasOrder || orderResult.outOfRange {
          ctx.status = MonsterStatus.failed;
          ctx.lastError = "Під час відкриття 11 не вдалося нормалізувати перестановку видимої краплі.";
          return;
        }
        const alias = installOrderAliases(orderResult.order);
        const pours = patchedPours(i, dropResult.value, ctx.patch04StoneTable[i], bowls, alias);
        legacySnapshotBowlUpdatePatched(i, dropResult.value, ctx.patch04StoneTable[i],
                                        orderResult.order, pours, bowls);

        metrics.bump(ctx, "discovery11.visibleDrop.calls");
        metrics.bump(ctx, "discovery11.permutation.calls");
        metrics.bump(ctx, "discovery11.bowlUpdate.calls");

        if i == 46 {
          ctx.discovery11Drop46Value = dropResult.value;
          ctx.discovery11Drop46Rank0 = orderResult.legacyRank0;
          ctx.discovery11OrderAtDrop46 = orderResult.order;
        }
      }

      ctx.discovery11PrePostStirBowls = bowls;
      ctx.discovery11VisibleDropCount = 46;
      ctx.status = MonsterStatus.discovery11Prepared;
      ctx.phase = MonsterPhase.stoppedAtDiscovery11PreparedBoundary;
    }
  }

  proc makeDiscovery11PreparedContext(const ref calculationDay: bigint,
                                      const ref targetDay: bigint): MonsterContext {
    var ctx = makePatch10Context(calculationDay, targetDay);
    if ctx.status != MonsterStatus.patch10Only ||
       ctx.phase != MonsterPhase.stoppedAtPatch10Boundary {
      ctx.status = MonsterStatus.failed;
      ctx.lastError = "Підготовка до відкриття 11 не отримала коректного контексту латки 10.";
      return ctx;
    }

    var metrics: BaseMetricsManager;
    metrics.bump(ctx, "discovery11.calls");
    var dispatcher: Discovery11PreparationDispatcher;
    dispatcher.dispatch(ctx);
    return ctx;
  }

  record Discovery11Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.discovery11Order46Overwritten;
      const post = legacyPostStir12(ctx.discovery11PrePostStirBowls);
      ctx.discovery11FinalBowls = post.bowls;
      ctx.discovery11OverwrittenOrder = post.finalOrder;
      ctx.discovery11QueryOrder = post.finalOrder;
      ctx.discovery11PostStirSavedSums = post.savedSums;
      ctx.discovery11PostStirOrderNumbers = post.orderNumbers;
      ctx.discovery11PostStirOrders = post.orders;
      ctx.discovery11PostStirCount = 12;

      var metrics: BaseMetricsManager;
      for stir in 1..12 do metrics.bump(ctx, "discovery11.postStir.calls");
      metrics.bump(ctx, "discovery11.overwriteDetected.calls");

      for queriedId in 1..6 {
        const correctNext = discovery11NextInOrder(ctx.discovery11OrderAtDrop46, queriedId);
        const overwrittenNext = discovery11NextInOrder(ctx.discovery11QueryOrder, queriedId);
        if correctNext == overwrittenNext then
          ctx.discovery11SuccessorControlCount += 1;
        else
          ctx.discovery11SuccessorMismatchCount += 1;
      }

      ctx.branchTrace.pushBack("DISCOVERY_11_ORDER_46_OVERWRITTEN_BY_POSTSTIR12");
      ctx.status = MonsterStatus.discovery11Only;
      ctx.phase = MonsterPhase.stoppedAtDiscovery11Boundary;
    }
  }

  proc makeDiscovery11Context(const ref calculationDay: bigint,
                              const ref targetDay: bigint): MonsterContext {
    var ctx = makeDiscovery11PreparedContext(calculationDay, targetDay);
    if ctx.status != MonsterStatus.discovery11Prepared ||
       ctx.phase != MonsterPhase.stoppedAtDiscovery11PreparedBoundary then return ctx;

    var dispatcher: Discovery11Dispatcher;
    dispatcher.dispatch(ctx);
    return ctx;
  }

  record Patch11Dispatcher {
    proc ref dispatch(ref ctx: MonsterContext) {
      ctx.phase = MonsterPhase.patch11LatchOrder46;

      // Порядок чаш фіксуємо лише раз, до першого пізнього перемішування, яке може його змінити.
      ctx.patch11OrderAt46Latch = ctx.discovery11OrderAtDrop46;
      ctx.patch11LatchWriteCount = 1;

      const post = legacyPostStir12(ctx.discovery11PrePostStirBowls);
      ctx.patch11PostStirFinalOrder = post.finalOrder;
      ctx.patch11FinalBowls = post.bowls;
      ctx.patch11PostStirSavedSums = post.savedSums;
      ctx.patch11PostStirOrderNumbers = post.orderNumbers;
      ctx.patch11PostStirOrders = post.orders;
      ctx.patch11PostStirCount = 12;

      // У подальших запитах навмисно не використовуємо змінний порядок після перемішувань.
      ctx.patch11QueryOrder = ctx.patch11OrderAt46Latch;

      var metrics: BaseMetricsManager;
      metrics.bump(ctx, "patch11.calls");
      metrics.bump(ctx, "patch11.latch.write.calls");
      for stir in 1..12 do metrics.bump(ctx, "patch11.postStir.calls");

      for queriedId in 1..6 {
        const expectedNext = discovery11NextInOrder(ctx.patch11OrderAt46Latch, queriedId);
        const actualNext = discovery11NextInOrder(ctx.patch11QueryOrder, queriedId);
        metrics.bump(ctx, "patch11.query.calls");
        if expectedNext == actualNext {
          ctx.patch11SuccessorCorrectCount += 1;
          metrics.bump(ctx, "patch11.query.correct.calls");
        } else {
          ctx.patch11SuccessorMismatchCount += 1;
        }
      }

      ctx.branchTrace.pushBack("PATCH_11_LATCH_ORDER_AT_DROP46_BEFORE_POSTSTIR12");
      ctx.status = MonsterStatus.patch11Only;
      ctx.phase = MonsterPhase.stoppedAtPatch11Boundary;
    }
  }

  proc makePatch11Context(const ref calculationDay: bigint,
                          const ref targetDay: bigint): MonsterContext {
    var ctx = makeDiscovery11PreparedContext(calculationDay, targetDay);
    if ctx.status != MonsterStatus.discovery11Prepared ||
       ctx.phase != MonsterPhase.stoppedAtDiscovery11PreparedBoundary then return ctx;

    var dispatcher: Patch11Dispatcher;
    dispatcher.dispatch(ctx);
    return ctx;
  }
}