use BigInteger;
use List;
use ExactMath only M, FOUNDATION_DAY;
use Discovery13BiasedSelector only Discovery13Stream;
use Discovery16LegacyYearMaximum;
use Discovery17LegacyAnchorTie;
use Patch17AnchorTie;

proc appendPair(ref candidates: list(Discovery16YearCandidate),
                const ref day: bigint, opening: int, closing: int,
                startOffset: int, endOffset: int) {
  var candidate: Discovery16YearCandidate;
  candidate.openIndex = opening;
  candidate.closeIndex = closing;
  candidate.openDay = day + startOffset;
  candidate.closeDay = day + endOffset;
  candidates.pushBack(candidate);
}

proc main() {
  const day = FOUNDATION_DAY;
  var raw = new list(Discovery16YearCandidate);
  // Синтетичні узгоджені пари, не реальні ворота календаря.
  appendPair(raw, day, -2, 8, -400, 600);
  appendPair(raw, day, -5, 9, -700, 800);
  appendPair(raw, day, -4, 6, -600, 400);
  appendPair(raw, day, -1, 5, -200, 300);
  appendPair(raw, day, -3, 7, -500, 500);
  // Окремі свідки попередніх обмежень.
  appendPair(raw, day, -20, 20, -2900, 2880);
  appendPair(raw, day, 0, 6, 0, 400);
  appendPair(raw, day, -30, -24, -5000, -4000);
  appendPair(raw, day, -2, 3, -400, 100);
  appendPair(raw, day, -40, -34, -6100, -5849);

  writeln("ANCHOR|5000|", day);
  for k in 0..<raw.size {
    const candidate = raw[k];
    writeln("RAW|", k, "|", candidate.openIndex, "|", candidate.closeIndex,
            "|", candidate.openDay, "|", candidate.closeDay);
  }
  const expectedOpening: [1..5] int = [-1, -4, -3, -2, -5];
  var naturalContext = makeDiscovery17Context(day);
  const natural = askDiscovery17(naturalContext);

  for caseId in 1..6 {
    var ctx = makePatch17Context(day);
    var stream: Discovery13Stream;
    if caseId <= 5 {
      stream.first = caseId;
      stream.step = 1;
    } else {
      stream = natural;
    }
    const picked = dispatchPatch17(ctx, stream, raw);
    if ctx.prior.anchorYear != 5000 || ctx.calls != 1 || ctx.prior.calls != 1 ||
       ctx.tieRuns != 1 || ctx.movedPairs != 2 ||
       ctx.historicalSort.filterCalls != 1 || ctx.historicalSort.selectionCalls != 0 ||
       ctx.prior.containmentRejects != 3 ||
       ctx.prior.prior.rejectedByPatch != 2 ||
       ctx.prior.prior.filterCalls != 1 ||
       ctx.prior.prior.prior.manager.filterCalls != 1 ||
       ctx.prior.prior.prior.manager.selectionCalls != 1 ||
       ctx.prior.prior.prior.prior.shortDispatches != 1 ||
       ctx.prior.prior.prior.prior.wideDispatches != 0 ||
       picked.rawCandidateCount != 10 || picked.candidateCount != 5 ||
       picked.discardedCandidateCount != 5 ||
       picked.rank < 1 || picked.rank > 5 ||
       picked.selected.openIndex != expectedOpening[picked.rank:int] then
      halt("Не виконано виправлений контракт року 5000.");
    if caseId <= 5 && picked.rank != caseId then
      halt("Спрямований потік не повернув потрібний ранг.");
    writeln("CASE|", caseId, "|", stream.first, "|", stream.step,
            "|", picked.rank, "|", picked.selected.openIndex,
            "|", picked.selected.closeIndex, "|", picked.selected.openDay,
            "|", picked.selected.closeDay);
    for k in 0..<picked.orderedCandidates.size {
      const candidate = picked.orderedCandidates[k];
      if candidate.openIndex != expectedOpening[k+1] then
        halt("Виправлений порядок не підтверджено.");
      writeln("ORDER|", caseId, "|", k, "|", candidate.openIndex,
              "|", candidate.closeIndex, "|", candidate.openDay,
              "|", candidate.closeDay);
    }
  }
  // Незалежні перестановки лише п'яти допустимих синтетичних пар.
  var permutations = 0;
  for a in 0..<5 do for b in 0..<5 do for c in 0..<5 do
    for d in 0..<5 do for e in 0..<5 {
      if a == b || a == c || a == d || a == e || b == c ||
         b == d || b == e || c == d || c == e || d == e then continue;
      var sample = new list(Discovery16YearCandidate);
      sample.pushBack(raw[a]);
      sample.pushBack(raw[b]);
      sample.pushBack(raw[c]);
      sample.pushBack(raw[d]);
      sample.pushBack(raw[e]);
      var manager: Discovery16YearMaximumManager;
      var ordered = manager.legacyCandidates(sample);
      var groups = 0;
      var moves = 0;
      repairEqualLengthRuns(ordered, groups, moves);
      if groups != 1 || ordered.size != 5 then halt("Некоректна група перестановки.");
      for k in 0..<5 {
        if ordered[k].openIndex != expectedOpening[k+1] then
          halt("Перестановка змінила виправлений порядок.");
      }
      permutations += 1;
      writeln("PERM|", permutations, "|", a, "|", b, "|", c, "|", d, "|", e,
              "|", ordered[0].openIndex, "|", ordered[1].openIndex,
              "|", ordered[2].openIndex, "|", ordered[3].openIndex,
              "|", ordered[4].openIndex, "|", groups, "|", moves);
    }
  if permutations != 120 then halt("Неповний перебір перестановок.");
  // Дві окремі групи, одиночний елемент і стабільність рівних днів відкриття.
  var twoGroups = new list(Discovery16YearCandidate);
  appendPair(twoGroups, day, -1, 5, -200, 300);
  appendPair(twoGroups, day, -4, 6, -300, 200);
  appendPair(twoGroups, day, -7, 3, -300, 200);
  appendPair(twoGroups, day, -8, 4, -500, 400);
  appendPair(twoGroups, day, -9, 4, -400, 600);
  appendPair(twoGroups, day, -10, 4, -600, 400);
  var groups = 0;
  var moves = 0;
  repairEqualLengthRuns(twoGroups, groups, moves);
  if groups != 2 || moves != 3 ||
     twoGroups[0].openIndex != -4 || twoGroups[1].openIndex != -7 ||
     twoGroups[2].openIndex != -1 || twoGroups[3].openIndex != -8 ||
     twoGroups[4].openIndex != -10 || twoGroups[5].openIndex != -9 then
    halt("Не збережено межі груп або стабільність рівних днів.");
  writeln("GROUPS|", groups, "|", moves, "|", twoGroups[0].openIndex,
          "|", twoGroups[1].openIndex, "|", twoGroups[2].openIndex,
          "|", twoGroups[3].openIndex, "|", twoGroups[4].openIndex,
          "|", twoGroups[5].openIndex);
  writeln("STAGE_35_PATCH17_GREEN");
}
