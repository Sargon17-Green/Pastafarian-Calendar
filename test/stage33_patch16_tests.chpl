use BigInteger;
use List;
use ExactMath only M, FOUNDATION_DAY;
use NormativeOracle only GateOracle;
use Discovery13BiasedSelector only Discovery13Stream;
use Discovery14LegacyWideSelector;
use Patch14WideSelector only patch14Pick;
use Discovery16LegacyYearMaximum;
use Patch16YearMaximum;

const TEST_MIN_YEAR_DAYS = 252;
const TEST_NORMATIVE_YEAR_MAX = 5778;
const TEST_COVER_RADIUS = 5782;

proc appendRealCandidates(ref gates: GateOracle,
                          const ref calculationDay: bigint,
                          ref candidates: list(Discovery16YearCandidate),
                          ref realCandidateCount: int,
                          ref realLegacyExcessCount: int) {
  gates.ensureGatesCover(calculationDay - TEST_COVER_RADIUS,
                         calculationDay + TEST_COVER_RADIUS);

  for openIndex in gates.minKnownGateIndex..<gates.maxKnownGateIndex {
    for closeIndex in (openIndex + 6)..gates.maxKnownGateIndex {
      const openDay = gates.gateDay(openIndex);
      const closeDay = gates.gateDay(closeIndex);
      const candidateLength = closeDay - openDay;

      if candidateLength < TEST_MIN_YEAR_DAYS ||
         candidateLength > TEST_COVER_RADIUS then continue;
      if !(openDay < calculationDay && calculationDay <= closeDay) then continue;

      var candidate: Discovery16YearCandidate;
      candidate.openIndex = openIndex;
      candidate.closeIndex = closeIndex;
      candidate.openDay = openDay;
      candidate.closeDay = closeDay;
      candidates.pushBack(candidate);
      realCandidateCount += 1;
      if candidateLength > TEST_NORMATIVE_YEAR_MAX &&
         candidateLength <= LEGACY_YEAR_MAX then
        realLegacyExcessCount += 1;
    }
  }
}

proc appendBoundaryCandidates(const ref calculationDay: bigint,
                              ref candidates: list(Discovery16YearCandidate),
                              ref boundaryExtraCount: int,
                              ref excludedBoundaryCount: int) {
  const lengths: [1..6] int = [5777, 5778, 5779, 5780, 5781, 5782];
  for k in 1..6 {
    var candidate: Discovery16YearCandidate;
    candidate.openIndex = 1000000 + 10*k;
    candidate.closeIndex = candidate.openIndex + 6;
    candidate.openDay = calculationDay - lengths[k];
    candidate.closeDay = calculationDay;
    candidates.pushBack(candidate);

    if lengths[k] > TEST_NORMATIVE_YEAR_MAX &&
       lengths[k] <= LEGACY_YEAR_MAX then
      boundaryExtraCount += 1;
    if lengths[k] == 5782 then excludedBoundaryCount += 1;
  }
}


proc appendControl(ref candidates: list(Discovery16YearCandidate),
                   const ref day: bigint, opening: int, gaps: int, length: int) {
  var candidate: Discovery16YearCandidate;
  candidate.openIndex = opening;
  candidate.closeIndex = opening + gaps;
  candidate.openDay = day - length;
  candidate.closeDay = day;
  candidates.pushBack(candidate);
}

proc runCase(caseId: int, const ref day: bigint,
             const ref stream: Discovery13Stream,
             const ref raw: list(Discovery16YearCandidate),
             expectedCount: int, expectedPatchedRejects: int,
             expectedLength: int) {
  var ctx = makePatch16Context(day, day);
  const picked = dispatchPatch16(ctx, stream, raw);
  if !ctx.finished || ctx.filterCalls != 1 ||
     ctx.rejectedByPatch != expectedPatchedRejects ||
     ctx.prior.manager.filterCalls != 1 ||
     ctx.prior.manager.selectionCalls != 1 ||
     ctx.prior.prior.shortDispatches != 1 ||
     ctx.prior.prior.wideDispatches != 0 ||
     picked.rawCandidateCount != raw.size ||
     picked.candidateCount != expectedCount ||
     picked.discardedCandidateCount != raw.size - expectedCount ||
     picked.selected.closeDay - picked.selected.openDay != expectedLength then
    halt("Не виконано контракт маршруту Patch16.");
  writeln("CASE|", caseId, "|", stream.first, "|", stream.step,
          "|", raw.size, "|", picked.candidateCount, "|", ctx.rejectedByPatch,
          "|", picked.rank, "|", picked.selected.openIndex, "|", picked.selected.closeIndex,
          "|", picked.selected.closeDay - picked.selected.openDay);
  for k in 0..<raw.size {
    const candidate = raw[k];
    writeln("RAW|", caseId, "|", k, "|", candidate.openIndex, "|", candidate.closeIndex,
            "|", candidate.openDay, "|", candidate.closeDay);
  }
  for k in 0..<picked.orderedCandidates.size {
    const candidate = picked.orderedCandidates[k];
    writeln("ORDER|", caseId, "|", k, "|", candidate.openIndex, "|", candidate.closeIndex,
            "|", candidate.openDay, "|", candidate.closeDay);
  }
}

proc main() {
  if LEGACY_YEAR_MAX != 5781 || REAL_YEAR_MAX_PATCH != 5778 then
    halt("Змінено історичну або виправлену межу.");
  const day = FOUNDATION_DAY;
  var gates: GateOracle;
  var baseline = new list(Discovery16YearCandidate);
  var realCount = 0;
  var realExcess = 0;
  var boundaryExtra = 0;
  var excluded = 0;
  appendRealCandidates(gates, day, baseline, realCount, realExcess);
  appendBoundaryCandidates(day, baseline, boundaryExtra, excluded);
  if realCount != 43 || realExcess != 0 || baseline.size != 49 ||
     boundaryExtra != 3 || excluded != 1 then
    halt("Корпус Stage32 не відтворено.");

  var oldNatural = makeDiscovery16Context(day, day);
  const natural = discovery14Ask(oldNatural.prior, 1, new bigint(10));
  const legacyNatural = dispatchDiscovery16(oldNatural, natural, baseline);
  var directed: Discovery13Stream;
  directed.first = M;
  directed.step = -1;
  var oldDirected = makeDiscovery16Context(day, day);
  const legacyDirected = dispatchDiscovery16(oldDirected, directed, baseline);
  if legacyNatural.candidateCount != 48 || legacyNatural.rank != 44 ||
     legacyNatural.selected.closeDay - legacyNatural.selected.openDay != 5777 ||
     legacyDirected.candidateCount != 48 || legacyDirected.rank != 48 ||
     legacyDirected.selected.closeDay - legacyDirected.selected.openDay != 5781 then
    halt("Історична розбіжність Stage32 не збережена.");
  writeln("LEGACY|1|48|", legacyNatural.rank, "|",
          legacyNatural.selected.closeDay - legacyNatural.selected.openDay);
  writeln("LEGACY|2|48|", legacyDirected.rank, "|",
          legacyDirected.selected.closeDay - legacyDirected.selected.openDay);
  runCase(1, day, natural, baseline, 45, 4, 5349);
  runCase(2, day, directed, baseline, 45, 4, 5778);

  var controls = new list(Discovery16YearCandidate);
  appendControl(controls, day, 200, 6, 5778);
  appendControl(controls, day, 90, 6, 252);
  appendControl(controls, day, 20, 6, 5778);
  appendControl(controls, day, 80, 6, 251);
  appendControl(controls, day, 70, 5, 252);
  appendControl(controls, day, 60, 6, 5779);
  appendControl(controls, day, 50, 6, 5780);
  appendControl(controls, day, 40, 6, 5781);
  appendControl(controls, day, 30, 6, 5782);
  var first: Discovery13Stream;
  first.first = 1;
  first.step = 1;
  runCase(3, day, first, controls, 3, 5, 252);
  runCase(4, day, directed, controls, 3, 5, 5778);
  writeln("STAGE_33_PATCH16_GREEN");
}
