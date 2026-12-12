use BigInteger;
use ExactMath only FOUNDATION_DAY;
use Patch18YearWalk;
use Discovery19YearNumberCache;
use Patch19GuardedYearCache;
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

proc samePayload(const ref a: YearCachePayload, const ref b: YearCachePayload): bool {
  return a.calculationDay == b.calculationDay && sameHistorical(a.year,b.year);
}

proc emitPayload(const ref got: YearCachePayload): string {
  const y = got.year;
  return got.calculationDay:string + "|" + y.number:string + "|" +
         y.openGateIndex:string + "|" + y.closeGateIndex:string + "|" +
         y.openGateDay:string + "|" + y.closeGateDay:string;
}

proc testReal(ref legacyCache: LegacyYearNumberCache, ref guardedCache: GuardedYearNumberCache,
              orderId: int, bucket: string, caseName: string,
              const ref wanted: YearCachePayload,
              oldHit: bool, oldWrong: bool, newHit: bool, replaced: bool) {
  const oldResult = legacyCache.legacyLookup(wanted);
  const oldBad = !samePayload(oldResult.value,wanted);
  if oldResult.hit != oldHit || oldBad != oldWrong then
    halt("Історична регресія DISCOVERY19 не відтворилася.");
  writeln("LEGACY|",orderId,"|",bucket,"|",caseName,"|",if oldResult.hit then 1 else 0,
          "|",emitPayload(oldResult.value),"|",if oldBad then 1 else 0);
  const now = guardedCache.lookupPatched(wanted);
  if now.hit != newHit || !samePayload(now.value,wanted) ||
     now.dayMismatch != replaced || now.openMismatch != replaced || now.closeMismatch != replaced then
    halt("PATCH19: неправильний результат реального запиту.");
  writeln("PATCH|",orderId,"|",bucket,"|",caseName,"|",if now.hit then 1 else 0,
          "|",if now.dayMismatch then 1 else 0,"|",if now.openMismatch then 1 else 0,
          "|",if now.closeMismatch then 1 else 0,"|",emitPayload(now.value));
}

proc testProbe(probeId: int, const ref original: YearCachePayload,
               const ref wanted: YearCachePayload, dayBad: bool, openBad: bool, closeBad: bool) {
  var cache: GuardedYearNumberCache;
  const cold = cache.lookupPatched(original);
  const warm = cache.lookupPatched(wanted);
  const repeatResult = cache.lookupPatched(wanted);
  if cold.hit || cold.dayMismatch || cold.openMismatch || cold.closeMismatch ||
     !samePayload(cold.value,original) ||
     warm.hit || warm.dayMismatch != dayBad || warm.openMismatch != openBad ||
     warm.closeMismatch != closeBad || !samePayload(warm.value,wanted) ||
     !repeatResult.hit || repeatResult.dayMismatch || repeatResult.openMismatch ||
     repeatResult.closeMismatch || !samePayload(repeatResult.value,wanted) ||
     cache.entries.size != 1 then halt("PATCH19: ізольована перевірка сторожа не пройшла.");
  writeln("PROBE|",probeId,"|",if warm.dayMismatch then 1 else 0,
          "|",if warm.openMismatch then 1 else 0,"|",if warm.closeMismatch then 1 else 0,
          "|",emitPayload(warm.value),"|",if repeatResult.hit then 1 else 0,"|",cache.entries.size);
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

  var legacyX: LegacyYearNumberCache;
  var legacyY: LegacyYearNumberCache;
  var guardedX: GuardedYearNumberCache;
  var guardedY: GuardedYearNumberCache;
  testReal(legacyX,guardedX,1,"X","A",a,false,false,false,false);
  testReal(legacyX,guardedX,2,"X","A",a,true,false,true,false);
  testReal(legacyX,guardedX,3,"X","B",b,true,true,false,true);
  testReal(legacyX,guardedX,4,"X","C",c,true,true,false,true);
  testReal(legacyX,guardedX,5,"X","D",d,false,false,false,false);
  testReal(legacyX,guardedX,6,"X","D",d,true,false,true,false);
  testReal(legacyY,guardedY,7,"Y","B",b,false,false,false,false);
  testReal(legacyY,guardedY,8,"Y","A",a,true,true,false,true);
  testReal(legacyY,guardedY,9,"Y","B",b,true,false,false,true);
  if guardedX.entries.size != 2 || guardedY.entries.size != 1 then
    halt("PATCH19: ключ більше не є лише номером року.");

  // Контрольовані штучні зміни по одному полю, не нові нормативні роки.
  var altered = a;
  altered.calculationDay += 1;
  testProbe(1,a,altered,true,false,false);
  altered = a;
  altered.year.openGateIndex -= 1;
  testProbe(2,a,altered,false,true,false);
  altered = a;
  altered.year.openGateDay -= 1;
  testProbe(3,a,altered,false,true,false);
  altered = a;
  altered.year.closeGateIndex += 1;
  testProbe(4,a,altered,false,false,true);
  altered = a;
  altered.year.closeGateDay += 1;
  testProbe(5,a,altered,false,false,true);
  const huge = new bigint(1) << 200;
  altered = a;
  altered.calculationDay += huge;
  testProbe(6,a,altered,true,false,false);
  altered = a;
  altered.calculationDay -= huge;
  testProbe(7,a,altered,true,false,false);
  writeln("STAGE_39_PATCH19_GREEN");
}
