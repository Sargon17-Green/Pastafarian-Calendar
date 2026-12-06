module Patch12LatchedSuccessor {
  use BigInteger;
  use MonsterBootstrap;
  use Discovery12FixedSuccessor;

  // The fixed-ID legacy function is intentionally retained in the scar.
  // The authoritative result instead follows the immutable drop46 order.
  proc latchedCircularSuccessor(const ref latch: [1..6] int, queriedId: int): int {
    if queriedId < 1 || queriedId > 6 then halt("Invalid bowl ID");
    for position in 1..6 {
      if latch[position] == queriedId {
        if position == 6 then return latch[1];
        return latch[position + 1];
      }
    }
    halt("Queried bowl missing from drop46 latch");
    return 0;
  }

  record Patch12Context {
    var scar: Discovery12Context;
    var actualSuccessors: [1..6] int;
    var queryCount: int = 0;
  }

  proc makePatch12Context(const ref c: bigint, const ref t: bigint): Patch12Context {
    var result: Patch12Context;
    result.scar = makeDiscovery12Context(c, t);
    for queriedId in 1..6 {
      result.actualSuccessors[queriedId] = latchedCircularSuccessor(result.scar.prior.patch11OrderAt46Latch, queriedId);
      result.queryCount += 1;
    }
    return result;
  }
}
