module Patch17AnchorTie {
  use BigInteger;
  use List;
  use Discovery13BiasedSelector only Discovery13Stream;
  use Discovery16LegacyYearMaximum;
  use Discovery17LegacyAnchorTie;
  use Patch16YearMaximum only REAL_YEAR_MAX_PATCH;

  record Patch17Context {
    var prior: Discovery17Context;
    var historicalSort: Discovery16YearMaximumManager;
    var tieRuns: int = 0;
    var movedPairs: int = 0;
    var calls: int = 0;
  }

  proc makePatch17Context(const ref day: bigint): Patch17Context {
    var ctx: Patch17Context;
    ctx.prior = makeDiscovery17Context(day);
    return ctx;
  }

  proc yearLength(const ref candidate: Discovery16YearCandidate): bigint {
    return candidate.closeDay - candidate.openDay;
  }

  // Сортування лише всередині максимальних груп однакової довжини.
  // Сусідні групи не обмінюються елементами; рівні дні відкриття стабільні.
  proc repairEqualLengthRuns(ref ordered: list(Discovery16YearCandidate),
                             ref tieRuns: int, ref movedPairs: int) {
    tieRuns = 0;
    movedPairs = 0;
    var first = 0;
    while first < ordered.size {
      var last = first + 1;
      while last < ordered.size {
        if yearLength(ordered[last]) != yearLength(ordered[first]) then break;
        last += 1;
      }
      if last - first > 1 {
        tieRuns += 1;
        for k in (first+1)..<last {
          var j = k;
          while j > first {
            if ordered[j-1].openDay <= ordered[j].openDay then break;
            const saved = ordered[j-1];
            ordered[j-1] = ordered[j];
            ordered[j] = saved;
            movedPairs += 1;
            j -= 1;
          }
        }
      }
      first = last;
    }
  }

  proc dispatchPatch17(ref ctx: Patch17Context,
                       const ref stream: Discovery13Stream,
                       const ref raw: list(Discovery16YearCandidate)): Discovery16YearSelection {
    if ctx.calls != 0 then halt("Контекст Patch17 уже використано.");
    ctx.calls += 1;
    var eligible = new list(Discovery16YearCandidate);
    var rejected = new list(Discovery16YearCandidate);
    for candidate in raw {
      const length = yearLength(candidate);
      if candidate.openDay < ctx.prior.calculationDay &&
         ctx.prior.calculationDay <= candidate.closeDay &&
         candidate.closeIndex - candidate.openIndex >= 6 &&
         length >= LEGACY_YEAR_MIN_DAYS && length <= REAL_YEAR_MAX_PATCH then
        eligible.pushBack(candidate);
      else
        rejected.pushBack(candidate);
    }
    // Спершу незмінний історичний сорт; потім локальна латка груп.
    var ordered = ctx.historicalSort.legacyCandidates(eligible);
    repairEqualLengthRuns(ordered, ctx.tieRuns, ctx.movedPairs);
    // Старий диспетчер повторює свої фільтри й стабільний сорт за довжиною.
    // Стабільність зберігає виправлені групи до єдиного вибору Patch14.
    // Відхилені пари передаємо також, щоб зберегти його лічильники.
    for candidate in rejected do ordered.pushBack(candidate);
    return dispatchDiscovery17(ctx.prior, stream, ordered);
  }
}
