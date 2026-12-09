module Discovery17LegacyAnchorTie {
  use BigInteger;
  use List;
  use Discovery13BiasedSelector only Discovery13Stream;
  use Discovery14LegacyWideSelector only discovery14Ask;
  use Discovery16LegacyYearMaximum;
  use Patch16YearMaximum;

  record Discovery17Context {
    var prior: Patch16Context;
    var calculationDay: bigint;
    var anchorYear: int = 5000;
    var containmentRejects: int = 0;
    var calls: int = 0;
  }

  proc makeDiscovery17Context(const ref calculationDay: bigint): Discovery17Context {
    var ctx: Discovery17Context;
    ctx.calculationDay = calculationDay;
    ctx.prior = makePatch16Context(calculationDay, calculationDay);
    return ctx;
  }

  proc askDiscovery17(const ref ctx: Discovery17Context): Discovery13Stream {
    return discovery14Ask(ctx.prior.prior.prior, 1, new bigint(10));
  }

  proc dispatchDiscovery17(ref ctx: Discovery17Context,
                          const ref stream: Discovery13Stream,
                          const ref raw: list(Discovery16YearCandidate)): Discovery16YearSelection {
    if ctx.calls != 0 then halt("Контекст року 5000 уже використано.");
    ctx.calls += 1;
    var covering = new list(Discovery16YearCandidate);
    for candidate in raw {
      if candidate.openDay < ctx.calculationDay &&
         ctx.calculationDay <= candidate.closeDay {
        covering.pushBack(candidate);
      } else {
        ctx.containmentRejects += 1;
      }
    }
    // Історичний дефект: однакові довжини лишаються в порядку надходження.
    // Відбір далі здійснює незмінний маршрут Patch16/Discovery16/Patch14.
    var result = dispatchPatch16(ctx.prior, stream, covering);
    result.rawCandidateCount = raw.size;
    result.discardedCandidateCount = raw.size - result.candidateCount;
    return result;
  }
}
