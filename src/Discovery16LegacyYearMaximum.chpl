module Discovery16LegacyYearMaximum {
  use BigInteger;
  use List;
  use Discovery13BiasedSelector;
  use Discovery14LegacyWideSelector;
  use Patch14WideSelector;

  const LEGACY_YEAR_MIN_DAYS = 252;
  const LEGACY_YEAR_MAX = 5781;

  enum Discovery16Status {
    fresh,
    selected
  }

  record Discovery16YearCandidate {
    var openIndex: int;
    var closeIndex: int;
    var openDay: bigint;
    var closeDay: bigint;
  }

  record Discovery16YearSelection {
    var rawCandidateCount: int = 0;
    var candidateCount: int = 0;
    var discardedCandidateCount: int = 0;
    var rank: bigint;
    var selected: Discovery16YearCandidate;
    var orderedCandidates: list(Discovery16YearCandidate);
    var shortDispatches: int = 0;
    var wideDispatches: int = 0;
  }

  record Discovery16YearMaximumManager {
    var filterCalls: int = 0;
    var selectionCalls: int = 0;
    var sortComparisons: int = 0;

    proc candidateComesBefore(const ref a: Discovery16YearCandidate,
                              const ref b: Discovery16YearCandidate): bool {
      return (a.closeDay - a.openDay) < (b.closeDay - b.openDay);
    }

    proc ref legacyCandidates(
      const ref rawCandidates: list(Discovery16YearCandidate)
    ): list(Discovery16YearCandidate) {
      filterCalls += 1;
      var ordered = new list(Discovery16YearCandidate);

      for candidate in rawCandidates {
        const candidateLength = candidate.closeDay - candidate.openDay;
        if candidateLength < LEGACY_YEAR_MIN_DAYS ||
           candidateLength > LEGACY_YEAR_MAX then continue;

        var insertion = 0;
        while insertion < ordered.size {
          sortComparisons += 1;
          if candidateComesBefore(candidate, ordered[insertion]) then break;
          insertion += 1;
        }
        // Стабільне сортування лише за довжиною — майбутній Patch17 тут відсутній.
        ordered.insert(insertion, candidate);
      }
      return ordered;
    }

    proc ref chooseCandidate(ref prior: Discovery14Context,
                    const ref stream: Discovery13Stream,
                    const ref rawCandidates: list(Discovery16YearCandidate)
    ): Discovery16YearSelection {
      var ordered = legacyCandidates(rawCandidates);
      if ordered.size == 0 then halt("Історичний відбір не залишив кандидатів року.");

      const chosen = patch14Pick(prior, stream, new bigint(ordered.size));
      const chosenIndex = chosen.selected:int - 1;
      if chosenIndex < 0 || chosenIndex >= ordered.size then
        halt("Вибір року повернув ранг поза впорядкованою родиною.");

      var result: Discovery16YearSelection;
      result.rawCandidateCount = rawCandidates.size;
      result.candidateCount = ordered.size;
      result.discardedCandidateCount = rawCandidates.size - ordered.size;
      result.rank = chosen.selected;
      result.selected = ordered[chosenIndex];
      result.orderedCandidates = ordered;
      result.shortDispatches = prior.shortDispatches;
      result.wideDispatches = prior.wideDispatches;
      selectionCalls += 1;
      return result;
    }
  }

  record Discovery16Context {
    var prior: Discovery14Context;
    var manager: Discovery16YearMaximumManager;
    var status: Discovery16Status = Discovery16Status.fresh;
    var selection: Discovery16YearSelection;
  }

  proc makeDiscovery16Context(const ref calculationDay: bigint,
                              const ref targetDay: bigint): Discovery16Context {
    var result: Discovery16Context;
    result.prior = makeDiscovery14Context(calculationDay, targetDay);
    return result;
  }

  proc dispatchDiscovery16(
    ref ctx: Discovery16Context,
    const ref stream: Discovery13Stream,
    const ref rawCandidates: list(Discovery16YearCandidate)
  ): Discovery16YearSelection {
    if ctx.status != Discovery16Status.fresh then
      halt("Контекст Discovery16 уже використано.");
    ctx.selection = ctx.manager.chooseCandidate(ctx.prior, stream, rawCandidates);
    ctx.status = Discovery16Status.selected;
    return ctx.selection;
  }
}
