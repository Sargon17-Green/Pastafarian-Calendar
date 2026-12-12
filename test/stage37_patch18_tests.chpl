use BigInteger;
use ExactMath only FOUNDATION_DAY;
use NormativeOracle only GateOracle, Year;
use Patch18YearWalk;

proc emitEstimate(id: int, const ref anchor: Year, const ref target: bigint) {
  writeln("ESTIMATE|", id, "|", target, "|", oldJumpGuess(anchor, target));
}

proc main() {
  var gates: GateOracle;
  const targets = [-15057704, -15057703, -15057702, -15053460, -15053459,
                   -15053458, -15047892, -15047891, -15061829];
  for (id, rawTarget) in zip(1..9, targets) {
    const target = new bigint(rawTarget);
    const r = findYearByWalkPatch(gates, FOUNDATION_DAY, target);
    const y = r.year;
    writeln("WALK|", id, "|", target, "|", y.number, "|",
            y.openGateIndex, "|", y.closeGateIndex, "|",
            y.openGateDay, "|", y.closeGateDay, "|", r.jumpGuess, "|",
            r.nextCalls, "|", r.previousCalls);
  }
  const anchor = anchorYear5000Patched(gates, FOUNDATION_DAY);
  const first = anchor.openGateDay + 1;
  const offsets = [-366, -365, -1, 0, 364, 365];
  for (id, offset) in zip(1..6, offsets) do
    emitEstimate(id, anchor, first + offset);
  const huge = new bigint(1) << 200;
  emitEstimate(7, anchor, first - huge);
  emitEstimate(8, anchor, first + huge);
  writeln("STAGE_37_PATCH18_GREEN");
}
