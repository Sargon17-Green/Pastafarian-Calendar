module Patch03Adapter {
  use BigInteger;

  // Виправляє історичну відстань лише за потреби, потім додає одиницю.
  proc applyPatch03(const ref legacyDistance: bigint,
                    const ref calculationDay: bigint,
                    const ref targetDay: bigint): bigint {
    const delta = targetDay - calculationDay;
    var chronological = delta;
    if chronological < 0 then chronological = -chronological;
    var corrected = legacyDistance;
    if corrected != chronological then corrected = chronological;
    return corrected + 1;
  }
}
