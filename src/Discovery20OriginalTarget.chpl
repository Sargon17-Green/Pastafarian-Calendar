module Discovery20OriginalTarget {
  use BigInteger;
  use Patch18YearWalk only HistoricalGateLedger, findYearByWalkPatch;
  use Discovery19YearNumberCache only YearCachePayload;
  use Patch19GuardedYearCache only GuardedYearNumberCache;
  use Discovery14LegacyWideSelector only Discovery14Context, makeDiscovery14Context, discovery14Ask;
  use Patch14WideSelector only patch14Pick;

  record StructureRequest {
    var payload: YearCachePayload;
    var targetDay: bigint;
    var cacheHit: bool;
  }

  record StructureChoice {
    var sauceDay: bigint;
    var bowls: [1..6] bigint;
    var latch: [1..6] int;
    var first: bigint;
    var step: int;
    var chosenRank: int;
    var cutletCount: int;
  }

  proc requestStructure(ref gates: HistoricalGateLedger, ref cache: GuardedYearNumberCache,
                        const ref cDay: bigint, const ref target: bigint): StructureRequest {
    const walk = findYearByWalkPatch(gates, cDay, target);
    const got = cache.lookupPatched(new YearCachePayload(cDay, walk.year));
    if got.value.calculationDay != cDay || got.value.year.number != walk.year.number ||
       got.value.year.openGateIndex != walk.year.openGateIndex ||
       got.value.year.closeGateIndex != walk.year.closeGateIndex ||
       got.value.year.openGateDay != walk.year.openGateDay ||
       got.value.year.closeGateDay != walk.year.closeGateDay ||
       target <= got.value.year.openGateDay || target > got.value.year.closeGateDay then
      halt("Рік не відповідає запиту структури.");
    return new StructureRequest(got.value, target, got.hit);
  }

  // Історичне припущення — соус поточної дати придатний для будови цілого року.
  proc oldStructureSauce(const ref cDay: bigint, const ref originalTargetDay: bigint): Discovery14Context {
    return makeDiscovery14Context(cDay, originalTargetDay);
  }

  proc chooseStructureCount(const ref req: StructureRequest, ref ctx: Discovery14Context,
                            const ref inputDay: bigint): StructureChoice {
    const gaps = req.payload.year.closeGateIndex - req.payload.year.openGateIndex;
    const size = min(17, gaps) - 5;
    if size < 1 then halt("Немає допустимої кількості котлет.");
    const stream = discovery14Ask(ctx, 2, new bigint(20));
    const pick = patch14Pick(ctx, stream, new bigint(size));
    if ctx.shortDispatches != 1 || ctx.wideDispatches != 0 ||
       pick.selected < 1 || pick.selected > size then halt("Некоректний вибір кількості.");
    var result: StructureChoice;
    result.sauceDay = inputDay;
    result.bowls = ctx.prior.scar.prior.patch11FinalBowls;
    result.latch = ctx.prior.scar.prior.patch11OrderAt46Latch;
    result.first = stream.first;
    result.step = stream.step;
    result.chosenRank = pick.selected:int;
    result.cutletCount = 5 + result.chosenRank;
    return result;
  }

  proc discoverStructure(const ref req: StructureRequest): StructureChoice {
    var old = oldStructureSauce(req.payload.calculationDay, req.targetDay);
    return chooseStructureCount(req, old, req.targetDay);
  }
}
