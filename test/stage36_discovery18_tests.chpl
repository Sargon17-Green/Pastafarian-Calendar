use BigInteger;
use List;
use ExactMath only M, FOUNDATION_DAY;
use NormativeOracle;

proc sameYear(const ref a: Year, const ref b: Year): bool {
  return a.number == b.number &&
         a.openGateIndex == b.openGateIndex &&
         a.closeGateIndex == b.closeGateIndex &&
         a.openGateDay == b.openGateDay &&
         a.closeGateDay == b.closeGateDay;
}

proc emitYear(route: string, const ref value: Year) {
  writeln("YEAR|", route, "|", value.number, "|",
          value.openGateIndex, "|", value.closeGateIndex, "|",
          value.openGateDay, "|", value.closeGateDay);
}

proc emitYear5000Family(ref gates: GateOracle,
                        const ref calculationDay: bigint,
                        const ref selectedYear: Year) {
  gates.ensureGatesCover(calculationDay - YEAR_MAX_DAYS,
                         calculationDay + YEAR_MAX_DAYS);
  var family = new list(YearCandidate);

  for openIndex in gates.minKnownGateIndex..<gates.maxKnownGateIndex {
    for closeIndex in (openIndex + 1)..gates.maxKnownGateIndex {
      if closeIndex - openIndex < MIN_GATE_GAPS_PER_YEAR then continue;
      const openDay = gates.gateDay(openIndex);
      const closeDay = gates.gateDay(closeIndex);
      const length = closeDay - openDay;
      if length < YEAR_MIN_DAYS then continue;
      if length > YEAR_MAX_DAYS then break;
      if !(openDay < calculationDay && calculationDay <= closeDay) then continue;

      const candidate = new YearCandidate(openIndex, closeIndex, openDay, closeDay);
      var insertion = 0;
      while insertion < family.size {
        if gates.candidateComesBefore(candidate, family[insertion]) then break;
        insertion += 1;
      }
      family.insert(insertion, candidate);
    }
  }

  if family.size != 43 then halt("Рік 5000 має не 43 кандидатні пари.");
  const stream = askBowl(sauce(calculationDay, calculationDay),
                         1, SEAL_YEAR_5000);
  const rank = chooseRank(stream, family.size);
  const chosen = family[rank:int - 1];

  if selectedYear.number != new bigint(5000) ||
     selectedYear.openGateIndex != chosen.openIndex ||
     selectedYear.closeGateIndex != chosen.closeIndex ||
     selectedYear.openGateDay != chosen.openDay ||
     selectedYear.closeGateDay != chosen.closeDay then
    halt("Результат year5000 не збігається з незалежно виведеною родиною.");

  writeln("FAMILY|YEAR5000|", family.size);
  for ordinal in 0..<family.size {
    const candidate = family[ordinal];
    writeln("CANDIDATE|YEAR5000|", ordinal, "|",
            candidate.openIndex, "|", candidate.closeIndex, "|",
            candidate.openDay, "|", candidate.closeDay, "|",
            candidate.closeDay - candidate.openDay);
  }
  writeln("STREAM|YEAR5000|", SEAL_YEAR_5000, "|", calculationDay, "|",
          stream.first, "|", stream.directionStep, "|", family.size, "|", rank);
  emitYear("YEAR5000", selectedYear);
}

proc emitNextFamily(ref gates: GateOracle,
                    const ref calculationDay: bigint,
                    const ref knownYear: Year,
                    const ref selectedYear: Year,
                    route: string) {
  const openIndex = knownYear.closeGateIndex;
  const openDay = gates.ensureGateIndex(openIndex);
  gates.ensureGatesCover(openDay, openDay + YEAR_MAX_DAYS);

  var family = new list(int);
  var closeIndex = openIndex + 1;
  while true {
    const closeDay = gates.ensureGateIndex(closeIndex);
    const length = closeDay - openDay;
    if length > YEAR_MAX_DAYS then break;
    if closeIndex - openIndex >= MIN_GATE_GAPS_PER_YEAR &&
       length >= YEAR_MIN_DAYS then
      family.pushBack(closeIndex);
    closeIndex += 1;
  }
  if family.size == 0 then halt("Наступний рік не має кандидатів.");

  const stream = askBowl(sauce(calculationDay, openDay),
                         1, SEAL_NEXT_YEAR);
  const rank = chooseRank(stream, family.size);
  const chosenCloseIndex = family[rank:int - 1];
  const chosenCloseDay = gates.gateDay(chosenCloseIndex);

  if selectedYear.number != knownYear.number + new bigint(1) ||
     selectedYear.openGateIndex != openIndex ||
     selectedYear.closeGateIndex != chosenCloseIndex ||
     selectedYear.openGateDay != openDay ||
     selectedYear.closeGateDay != chosenCloseDay then
    halt("Результат nextYear не збігається з кандидатною родиною.");

  writeln("FAMILY|", route, "|", family.size);
  for ordinal in 0..<family.size {
    const candidateCloseIndex = family[ordinal];
    const candidateCloseDay = gates.gateDay(candidateCloseIndex);
    writeln("CANDIDATE|", route, "|", ordinal, "|",
            openIndex, "|", candidateCloseIndex, "|",
            openDay, "|", candidateCloseDay, "|",
            candidateCloseDay - openDay);
  }
  writeln("STREAM|", route, "|", SEAL_NEXT_YEAR, "|", openDay, "|",
          stream.first, "|", stream.directionStep, "|", family.size, "|", rank);
  emitYear(route, selectedYear);
}

proc emitPreviousFamily(ref gates: GateOracle,
                        const ref calculationDay: bigint,
                        const ref knownYear: Year,
                        const ref selectedYear: Year,
                        route: string) {
  const closeIndex = knownYear.openGateIndex;
  const closeDay = gates.ensureGateIndex(closeIndex);
  gates.ensureGatesCover(closeDay - YEAR_MAX_DAYS, closeDay);

  var family = new list(int);
  var openIndex = closeIndex - 1;
  while true {
    const openDay = gates.ensureGateIndex(openIndex);
    const length = closeDay - openDay;
    if length > YEAR_MAX_DAYS then break;
    if closeIndex - openIndex >= MIN_GATE_GAPS_PER_YEAR &&
       length >= YEAR_MIN_DAYS then
      family.pushBack(openIndex);
    openIndex -= 1;
  }
  if family.size == 0 then halt("Попередній рік не має кандидатів.");

  const stream = askBowl(sauce(calculationDay, closeDay),
                         1, SEAL_PREVIOUS_YEAR);
  const rank = chooseRank(stream, family.size);
  const chosenOpenIndex = family[rank:int - 1];
  const chosenOpenDay = gates.gateDay(chosenOpenIndex);

  if selectedYear.number != knownYear.number - new bigint(1) ||
     selectedYear.openGateIndex != chosenOpenIndex ||
     selectedYear.closeGateIndex != closeIndex ||
     selectedYear.openGateDay != chosenOpenDay ||
     selectedYear.closeGateDay != closeDay then
    halt("Результат previousYear не збігається з кандидатною родиною.");

  writeln("FAMILY|", route, "|", family.size);
  for ordinal in 0..<family.size {
    const candidateOpenIndex = family[ordinal];
    const candidateOpenDay = gates.gateDay(candidateOpenIndex);
    writeln("CANDIDATE|", route, "|", ordinal, "|",
            candidateOpenIndex, "|", closeIndex, "|",
            candidateOpenDay, "|", closeDay, "|",
            closeDay - candidateOpenDay);
  }
  writeln("STREAM|", route, "|", SEAL_PREVIOUS_YEAR, "|", closeDay, "|",
          stream.first, "|", stream.directionStep, "|", family.size, "|", rank);
  emitYear(route, selectedYear);
}

proc emitBoundary(ref gates: GateOracle,
                  caseId: int,
                  const ref calculationDay: bigint,
                  const ref targetDay: bigint,
                  const ref expectedYear: Year) {
  const actual = gates.findTargetYear(calculationDay, targetDay);
  if !sameYear(actual, expectedYear) then
    halt("findTargetYear повернув неочікуваний інтервал на межі.");
  if !(actual.openGateDay < targetDay && targetDay <= actual.closeGateDay) then
    halt("findTargetYear порушив відкриту нижню або включену верхню межу.");

  writeln("BOUNDARY|", caseId, "|", targetDay, "|", actual.number, "|",
          actual.openGateIndex, "|", actual.closeGateIndex, "|",
          actual.openGateDay, "|", actual.closeGateDay);
}

proc verifyRejectionProbe(count: int, directionStep: int, expectedRank: int) {
  var stream: AnswerStream;
  stream.first = M;
  stream.directionStep = directionStep;
  const rank = chooseRank(stream, count);
  if rank != new bigint(expectedRank) then
    halt("Відхилення потоку повернуло неправильний ранг.");
  writeln("REJECTION|", count, "|", directionStep, "|", rank);
}

proc verifyRejectionSampling() {
  verifyRejectionProbe(43, 1, 1);
  verifyRejectionProbe(43, -1, 43);
  verifyRejectionProbe(5, 1, 1);
  verifyRejectionProbe(5, -1, 5);
  verifyRejectionProbe(6, 1, 1);
  verifyRejectionProbe(6, -1, 6);
}

proc main() {
  const calculationDay = FOUNDATION_DAY;
  var gates: GateOracle;

  const base = gates.year5000(calculationDay);
  emitYear5000Family(gates, calculationDay, base);

  const next1 = gates.nextYear(calculationDay, base);
  emitNextFamily(gates, calculationDay, base, next1, "NEXT1");
  const next2 = gates.nextYear(calculationDay, next1);
  emitNextFamily(gates, calculationDay, next1, next2, "NEXT2");

  const previous1 = gates.previousYear(calculationDay, base);
  emitPreviousFamily(gates, calculationDay, base, previous1, "PREV1");
  const previous2 = gates.previousYear(calculationDay, previous1);
  emitPreviousFamily(gates, calculationDay, previous1, previous2, "PREV2");

  if next1.openGateIndex != base.closeGateIndex ||
     next1.openGateDay != base.closeGateDay ||
     next2.openGateIndex != next1.closeGateIndex ||
     next2.openGateDay != next1.closeGateDay ||
     previous1.closeGateIndex != base.openGateIndex ||
     previous1.closeGateDay != base.openGateDay ||
     previous2.closeGateIndex != previous1.openGateIndex ||
     previous2.closeGateDay != previous1.openGateDay then
    halt("Прямі переходи років не суміжні.");

  emitBoundary(gates, 1, calculationDay, base.openGateDay - new bigint(1), previous1);
  emitBoundary(gates, 2, calculationDay, base.openGateDay, previous1);
  emitBoundary(gates, 3, calculationDay, base.openGateDay + new bigint(1), base);
  emitBoundary(gates, 4, calculationDay, base.closeGateDay - new bigint(1), base);
  emitBoundary(gates, 5, calculationDay, base.closeGateDay, base);
  emitBoundary(gates, 6, calculationDay, base.closeGateDay + new bigint(1), next1);
  emitBoundary(gates, 7, calculationDay, next1.closeGateDay, next1);
  emitBoundary(gates, 8, calculationDay, next1.closeGateDay + new bigint(1), next2);
  emitBoundary(gates, 9, calculationDay, previous1.openGateDay, previous2);
  verifyRejectionSampling();

  writeln("META|FOUNDATION_DAY|", calculationDay, "|M|", M);
  const minimum = gates.minKnownGateIndex;
  const maximum = gates.maxKnownGateIndex;
  writeln("GATE_BOUNDS|", minimum, "|", maximum, "|", maximum - minimum + 1);
  for gateIndex in minimum..maximum {
    writeln("GATE|", gateIndex, "|", gates.gateDay(gateIndex));
  }

  writeln("STAGE_36_DISCOVERY18_GREEN");
}
