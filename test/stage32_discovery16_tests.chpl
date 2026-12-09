use BigInteger;
use List;
use ExactMath only M, FOUNDATION_DAY;
use NormativeOracle only GateOracle;
use Discovery13BiasedSelector only Discovery13Stream;
use Discovery14LegacyWideSelector;
use Patch14WideSelector only patch14Pick;
use Discovery16LegacyYearMaximum;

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

proc normativeComesBefore(const ref a: Discovery16YearCandidate,
                          const ref b: Discovery16YearCandidate): bool {
  return (a.closeDay - a.openDay) < (b.closeDay - b.openDay);
}

// Незалежний тестовий еталон застосовує нормативну межу до сирих кандидатів.
proc normativeYearCandidates(
  const ref rawCandidates: list(Discovery16YearCandidate)
): list(Discovery16YearCandidate) {
  var ordered = new list(Discovery16YearCandidate);
  for candidate in rawCandidates {
    const candidateLength = candidate.closeDay - candidate.openDay;
    if candidateLength < TEST_MIN_YEAR_DAYS ||
       candidateLength > TEST_NORMATIVE_YEAR_MAX then continue;

    var insertion = 0;
    while insertion < ordered.size &&
          !normativeComesBefore(candidate, ordered[insertion]) do
      insertion += 1;
    ordered.insert(insertion, candidate);
  }
  return ordered;
}

proc main() {
  if LEGACY_YEAR_MAX != 5781 then halt("Неочікуване значення історичної межі.");

  const calculationDay = FOUNDATION_DAY;
  var gates: GateOracle;
  var rawCandidates = new list(Discovery16YearCandidate);
  var realCandidateCount = 0;
  var realLegacyExcessCount = 0;
  var boundaryExtraCount = 0;
  var excludedBoundaryCount = 0;

  appendRealCandidates(gates, calculationDay, rawCandidates,
                       realCandidateCount, realLegacyExcessCount);
  appendBoundaryCandidates(calculationDay, rawCandidates,
                           boundaryExtraCount, excludedBoundaryCount);

  if realCandidateCount == 0 then
    halt("Еталон воріт не породив реальних кандидатів для перевірки.");

  const normative = normativeYearCandidates(rawCandidates);
  if normative.size < 2 then halt("Нормативна родина кандидатів порожня.");

  // Природний потік проходить через прийнятий маршрут Discovery14/Patch14.
  var naturalContext = makeDiscovery16Context(calculationDay, calculationDay);
  const naturalStream = discovery14Ask(naturalContext.prior, 1, new bigint(10));
  const naturalLegacy = dispatchDiscovery16(naturalContext, naturalStream, rawCandidates);
  const naturalNormativePick =
    patch14Pick(naturalContext.prior, naturalStream, new bigint(normative.size));
  const naturalNormative =
    normative[naturalNormativePick.selected:int - 1];

  if naturalLegacy.candidateCount <= normative.size ||
     naturalLegacy.rank < 1 ||
     naturalLegacy.rank > naturalLegacy.candidateCount then
    halt("Природний маршрут не зберіг різницю множин або коректний ранг.");

  // Спрямований потік вибирає останній елемент обох родин і гарантує свідка.
  var directedStream: Discovery13Stream;
  directedStream.first = M;
  directedStream.step = -1;

  var directedContext = makeDiscovery16Context(calculationDay, calculationDay);
  const directedLegacy =
    dispatchDiscovery16(directedContext, directedStream, rawCandidates);
  const directedNormativePick =
    patch14Pick(directedContext.prior, directedStream, new bigint(normative.size));
  const directedNormative =
    normative[directedNormativePick.selected:int - 1];

  const legacyLength =
    directedLegacy.selected.closeDay - directedLegacy.selected.openDay;
  const normativeLength =
    directedNormative.closeDay - directedNormative.openDay;
  const naturalLegacyLength =
    naturalLegacy.selected.closeDay - naturalLegacy.selected.openDay;
  const naturalNormativeLength =
    naturalNormative.closeDay - naturalNormative.openDay;

  var count5779 = 0;
  var count5780 = 0;
  var count5781 = 0;
  for candidate in directedLegacy.orderedCandidates {
    const candidateLength = candidate.closeDay - candidate.openDay;
    if candidateLength == 5779 then count5779 += 1;
    if candidateLength == 5780 then count5780 += 1;
    if candidateLength == 5781 then count5781 += 1;
  }

  if boundaryExtraCount != 3 || excludedBoundaryCount != 1 then
    halt("Граничний корпус не охопив 5779–5782 дні.");
  if directedLegacy.candidateCount - normative.size < 3 then
    halt("Історична межа не додала очікуваних кандидатів.");
  if count5779 < 1 || count5780 < 1 || count5781 < 1 then
    halt("Історичний маршрут не зберіг усі три зайві довжини.");
  if legacyLength != 5781 || normativeLength != 5778 then
    halt("Спрямований вибір не виявив розбіжність 5781 проти 5778.");
  if directedLegacy.rank != new bigint(directedLegacy.candidateCount) ||
     directedNormativePick.selected != new bigint(normative.size) then
    halt("Спрямований потік не вибрав останній кандидат.");
  if directedContext.status != Discovery16Status.selected ||
     directedContext.manager.filterCalls != 1 ||
     directedContext.manager.selectionCalls != 1 ||
     directedContext.manager.sortComparisons == 0 then
    halt("Менеджер Discovery16 не пройшов повний маршрут.");
  if directedContext.prior.shortDispatches != 2 ||
     directedContext.prior.wideDispatches != 0 then
    halt("Вибір не пройшов двома короткими викликами Patch14.");
  if naturalContext.prior.shortDispatches != 2 ||
     naturalContext.prior.wideDispatches != 0 then
    halt("Природний потік не пройшов контрольований маршрут Patch14.");
  if directedLegacy.discardedCandidateCount !=
     directedLegacy.rawCandidateCount - directedLegacy.candidateCount then
    halt("Лічильник відкинутих кандидатів не узгоджується.");

  writeln("STAGE_32_LEGACY_YEAR_MAX=", LEGACY_YEAR_MAX);
  writeln("STAGE_32_NORMATIVE_YEAR_MAX=", TEST_NORMATIVE_YEAR_MAX);
  writeln("STAGE_32_COVERAGE|real_candidates=", realCandidateCount,
          "|real_legacy_excess=", realLegacyExcessCount,
          "|boundary_5779_5781=", boundaryExtraCount,
          "|excluded_5782=", excludedBoundaryCount,
          "|legacy_candidates=", directedLegacy.candidateCount,
          "|normative_candidates=", normative.size);
  writeln("STAGE_32_NATURAL_SELECTION|legacy_length=", naturalLegacyLength,
          "|normative_length=", naturalNormativeLength,
          "|legacy_rank=", naturalLegacy.rank,
          "|normative_rank=", naturalNormativePick.selected);
  writeln("STAGE_32_DIRECTED_SELECTION|legacy_length=", legacyLength,
          "|normative_length=", normativeLength,
          "|legacy_rank=", directedLegacy.rank,
          "|normative_rank=", directedNormativePick.selected);
  writeln("STAGE_32_DISCOVERY16_EXPECTED_RED");
  halt("STAGE_32_INTENTIONAL_RED");
}
