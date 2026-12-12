module Patch18YearWalk {
  use BigInteger;
  use ExactMath only floorDiv;
  use NormativeOracle only GateOracle, Year, YEAR_MIN_DAYS, YEAR_MAX_DAYS, MIN_GATE_GAPS_PER_YEAR;

  record YearWalkResult {
    var year: Year;
    var jumpGuess: bigint;
    var nextCalls: bigint;
    var previousCalls: bigint;
  }

  // Старе припущення збережено лише як телеметрію.
  proc oldJumpGuess(const ref anchor: Year, const ref targetDay: bigint): bigint {
    return anchor.number + floorDiv(targetDay - (anchor.openGateDay + 1), new bigint(365));
  }

  proc checkInterval(const ref y: Year) {
    const length = y.closeGateDay - y.openGateDay;
    if y.closeGateIndex - y.openGateIndex < MIN_GATE_GAPS_PER_YEAR ||
       length < YEAR_MIN_DAYS || length > YEAR_MAX_DAYS then
      halt("PATCH18: неприпустимий інтервал року.");
  }

  proc anchorYear5000Patched(ref gates: GateOracle, const ref calculationDay: bigint): Year {
    const y = gates.year5000(calculationDay);
    checkInterval(y);
    if y.number != 5000 ||
       !(y.openGateDay < calculationDay && calculationDay <= y.closeGateDay) then
      halt("PATCH18: неправильний якір року 5000.");
    return y;
  }

  proc patchedNextYear(ref gates: GateOracle, const ref calculationDay: bigint,
                       const ref prior: Year): Year {
    const y = gates.nextYear(calculationDay, prior);
    checkInterval(y);
    if y.number != prior.number + 1 ||
       y.openGateIndex != prior.closeGateIndex ||
       y.openGateDay != prior.closeGateDay then
      halt("PATCH18: наступний рік не суміжний.");
    return y;
  }

  proc patchedPreviousYear(ref gates: GateOracle, const ref calculationDay: bigint,
                           const ref prior: Year): Year {
    const y = gates.previousYear(calculationDay, prior);
    checkInterval(y);
    if y.number != prior.number - 1 ||
       y.closeGateIndex != prior.openGateIndex ||
       y.closeGateDay != prior.openGateDay then
      halt("PATCH18: попередній рік не суміжний.");
    return y;
  }

  proc findYearByWalkPatch(ref gates: GateOracle, const ref calculationDay: bigint,
                           const ref targetDay: bigint): YearWalkResult {
    const anchor = anchorYear5000Patched(gates, calculationDay);
    var y = anchor;
    var forward = new bigint(0);
    var backward = new bigint(0);
    while targetDay > y.closeGateDay {
      y = patchedNextYear(gates, calculationDay, y);
      forward += 1;
    }
    while targetDay <= y.openGateDay {
      y = patchedPreviousYear(gates, calculationDay, y);
      backward += 1;
    }
    if !(y.openGateDay < targetDay && targetDay <= y.closeGateDay) then
      halt("PATCH18: ціль поза знайденим роком.");
    if forward != 0 && backward != 0 then
      halt("PATCH18: змішано напрямки послідовного обходу.");
    // Телеметрія обчислюється після завершення авторитетного пошуку.
    return new YearWalkResult(y, oldJumpGuess(anchor, targetDay), forward, backward);
  }
}
