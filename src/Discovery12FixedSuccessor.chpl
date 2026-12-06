module Discovery12FixedSuccessor {
  use BigInteger;
  use MonsterBootstrap;

  // Deliberate Discovery12 legacy defect: numerical ID, not latched order.
  proc legacyFixedIdSuccessor(queriedId: int): int {
    if queriedId < 1 || queriedId > 6 then halt("Invalid bowl ID");
    if queriedId == 6 then return 1;
    return queriedId + 1;
  }

  record Discovery12Context {
    var prior: MonsterContext;
    var actualSuccessors: [1..6] int;
    var queryCount: int = 0;
  }

  proc makeDiscovery12Context(const ref c: bigint, const ref t: bigint): Discovery12Context {
    var result: Discovery12Context;
    result.prior = makePatch11Context(c, t);
    if result.prior.status != MonsterStatus.patch11Only ||
       result.prior.phase != MonsterPhase.stoppedAtPatch11Boundary then
      halt("Discovery12 requires Patch11 boundary");
    for queriedId in 1..6 {
      result.actualSuccessors[queriedId] = legacyFixedIdSuccessor(queriedId);
      result.queryCount += 1;
    }
    return result;
  }
}
