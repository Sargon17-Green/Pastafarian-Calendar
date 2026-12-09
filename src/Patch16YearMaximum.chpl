module Patch16YearMaximum {
  use BigInteger;
  use List;
  use Discovery13BiasedSelector only Discovery13Stream;
  use Discovery16LegacyYearMaximum;

  const REAL_YEAR_MAX_PATCH = 5778;

  record Patch16Context {
    var prior: Discovery16Context;
    var filterCalls: int = 0;
    var rejectedByPatch: int = 0;
    var finished: bool = false;
    var selection: Discovery16YearSelection;
  }

  proc makePatch16Context(const ref calculationDay: bigint,
                          const ref targetDay: bigint): Patch16Context {
    var ctx: Patch16Context;
    ctx.prior = makeDiscovery16Context(calculationDay, targetDay);
    return ctx;
  }

  proc dispatchPatch16(ref ctx: Patch16Context,
                       const ref stream: Discovery13Stream,
                       const ref rawCandidates: list(Discovery16YearCandidate)): Discovery16YearSelection {
    if ctx.finished then halt("Контекст Patch16 уже використано.");
    var eligible = new list(Discovery16YearCandidate);
    ctx.filterCalls += 1;
    // Додатковий фільтр перед старим сортуванням і вибором.
    // Історичний менеджер і його константа 5781 залишаються незмінними.
    for candidate in rawCandidates {
      const length = candidate.closeDay - candidate.openDay;
      if candidate.closeIndex - candidate.openIndex < 6 ||
         length > REAL_YEAR_MAX_PATCH {
        ctx.rejectedByPatch += 1;
        continue;
      }
      eligible.pushBack(candidate);
    }
    ctx.selection = dispatchDiscovery16(ctx.prior, stream, eligible);
    ctx.selection.rawCandidateCount = rawCandidates.size;
    ctx.selection.discardedCandidateCount = rawCandidates.size - ctx.selection.candidateCount;
    ctx.finished = true;
    return ctx.selection;
  }
}
