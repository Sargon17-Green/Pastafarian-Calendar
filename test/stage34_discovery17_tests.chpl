use BigInteger;
use List;
use ExactMath only M, FOUNDATION_DAY;
use Discovery13BiasedSelector only Discovery13Stream;
use Discovery16LegacyYearMaximum;
use Discovery17LegacyAnchorTie;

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
  const expectedOpening: [1..5] int = [-1, -2, -4, -3, -5];
  var naturalContext = makeDiscovery17Context(day);
  const natural = askDiscovery17(naturalContext);

  for caseId in 1..6 {
    var ctx = makeDiscovery17Context(day);
    var stream: Discovery13Stream;
    if caseId <= 5 {
      stream.first = caseId;
      stream.step = 1;
    } else {
      stream = natural;
    }
    const picked = dispatchDiscovery17(ctx, stream, raw);
    if ctx.anchorYear != 5000 || ctx.calls != 1 ||
       ctx.containmentRejects != 3 ||
       ctx.prior.rejectedByPatch != 2 ||
       ctx.prior.filterCalls != 1 ||
       ctx.prior.prior.manager.filterCalls != 1 ||
       ctx.prior.prior.manager.selectionCalls != 1 ||
       ctx.prior.prior.prior.shortDispatches != 1 ||
       picked.rawCandidateCount != 10 || picked.candidateCount != 5 ||
       picked.discardedCandidateCount != 5 ||
       picked.rank < 1 || picked.rank > 5 ||
       picked.selected.openIndex != expectedOpening[picked.rank:int] then
      halt("Не виконано історичний контракт року 5000.");
    if caseId <= 5 && picked.rank != caseId then
      halt("Спрямований потік не повернув потрібний ранг.");
    writeln("CASE|", caseId, "|", stream.first, "|", stream.step,
            "|", picked.rank, "|", picked.selected.openIndex,
            "|", picked.selected.closeIndex, "|", picked.selected.openDay,
            "|", picked.selected.closeDay);
    for k in 0..<picked.orderedCandidates.size {
      const candidate = picked.orderedCandidates[k];
      if candidate.openIndex != expectedOpening[k+1] then
        halt("Історичний стабільний порядок не збережено.");
      writeln("ORDER|", caseId, "|", k, "|", candidate.openIndex,
              "|", candidate.closeIndex, "|", candidate.openDay,
              "|", candidate.closeDay);
    }
  }
  writeln("STAGE_34_DISCOVERY17_EXPECTED_RED");
  halt("STAGE_34_INTENTIONAL_RED");
}
