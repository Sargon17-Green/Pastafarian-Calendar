use BigInteger;
use ExactMath only FOUNDATION_DAY;
use Patch18YearWalk;
use Discovery19YearNumberCache;
use NormativeOracle only GateOracle, Year;

proc sameHistorical(const ref a: HistoricalYear, const ref b: HistoricalYear): bool {
  return a.number == b.number && a.openGateIndex == b.openGateIndex &&
         a.closeGateIndex == b.closeGateIndex && a.openGateDay == b.openGateDay &&
         a.closeGateDay == b.closeGateDay;
}

proc emitBaseline(caseName: string, const ref day: bigint,
                  const ref actual: HistoricalYear, const ref expected: Year): YearCachePayload {
  if actual.number != expected.number || actual.openGateIndex != expected.openGateIndex ||
     actual.closeGateIndex != expected.closeGateIndex || actual.openGateDay != expected.openGateDay ||
     actual.closeGateDay != expected.closeGateDay then
    halt("Розбіжність попереднього історичного маршруту та еталона.");
  writeln("ORACLE|", caseName, "|", day, "|", expected.number, "|",
          expected.openGateIndex, "|", expected.closeGateIndex, "|",
          expected.openGateDay, "|", expected.closeGateDay);
  writeln("ACTUAL|", caseName, "|", day, "|", actual.number, "|",
          actual.openGateIndex, "|", actual.closeGateIndex, "|",
          actual.openGateDay, "|", actual.closeGateDay);
  return new YearCachePayload(day, actual);
}

proc checkLookup(ref cache: LegacyYearNumberCache, orderId: int,
                 caseName: string, refId: string,
                 const ref request: YearCachePayload, const ref stored: YearCachePayload,
                 expectedHit: bool, expectedWrong: bool) {
  const result = cache.legacyLookup(request);
  const got = result.value;
  const wrong = got.calculationDay != request.calculationDay ||
                !sameHistorical(got.year, request.year);
  if result.hit != expectedHit || wrong != expectedWrong ||
     got.calculationDay != stored.calculationDay || !sameHistorical(got.year, stored.year) then
    halt("Історична поведінка кешу не відповідає перевірюваній гіпотезі.");
  const y = got.year;
  writeln("LOOKUP|", orderId, "|", refId, "|", caseName, "|",
          if result.hit then 1 else 0, "|", got.calculationDay, "|",
          y.number, "|", y.openGateIndex, "|", y.closeGateIndex, "|",
          y.openGateDay, "|", y.closeGateDay, "|", if wrong then 1 else 0);
}

proc main() {
  var actualGates: HistoricalGateLedger;
  var oracleGates: GateOracle;
  const dayA = FOUNDATION_DAY;
  const dayB = FOUNDATION_DAY + 12000;
  const dayC = FOUNDATION_DAY - 12000;
  const yearA = anchorYear5000Patched(actualGates, dayA);
  const oracleA = oracleGates.year5000(dayA);
  const a = emitBaseline("A", dayA, yearA, oracleA);
  const b = emitBaseline("B", dayB, anchorYear5000Patched(actualGates, dayB),
                         oracleGates.year5000(dayB));
  const c = emitBaseline("C", dayC, anchorYear5000Patched(actualGates, dayC),
                         oracleGates.year5000(dayC));
  const d = emitBaseline("D", dayA, patchedNextYear(actualGates, dayA, yearA),
                         oracleGates.nextYear(dayA, oracleA));
  if a.year.number != 5000 || b.year.number != 5000 || c.year.number != 5000 ||
     d.year.number != 5001 || !(c.year.closeGateDay < a.year.openGateDay &&
                               a.year.closeGateDay < b.year.openGateDay) then
    halt("Не доведено три різні інтервали з одним номером року.");

  var firstCache: LegacyYearNumberCache;
  var secondCache: LegacyYearNumberCache;
  checkLookup(firstCache, 1, "A", "X", a, a, false, false);
  checkLookup(firstCache, 2, "A", "X", a, a, true, false);
  checkLookup(firstCache, 3, "B", "X", b, a, true, true);
  checkLookup(firstCache, 4, "C", "X", c, a, true, true);
  checkLookup(firstCache, 5, "D", "X", d, d, false, false);
  checkLookup(firstCache, 6, "D", "X", d, d, true, false);
  checkLookup(secondCache, 7, "B", "Y", b, b, false, false);
  checkLookup(secondCache, 8, "A", "Y", a, b, true, true);
  checkLookup(secondCache, 9, "B", "Y", b, b, true, false);
  writeln("STAGE_38_DISCOVERY19_EXPECTED_RED");
}
