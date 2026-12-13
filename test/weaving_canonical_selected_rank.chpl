// Канонічний вибір плетіння року 5000 на свіжій збірці. Лише дослідження.
// Не викликає експоненційного підрахунку WeavingCounter.countAll чи chooseMonthWeaving.
use BigInteger;
use List;
use ExactMath;
use NormativeOracle;

config const rootDecimal = "";

proc csvLengths(const ref values: list(int)): string {
  var csv = "";
  for value in values {
    if csv != "" then csv += ",";
    csv += value:string;
  }
  return csv;
}

proc main() {
  if rootDecimal == "" then halt("Немає точного незалежного підрахунку в корені.");
  const root = new bigint(rootDecimal);
  if root <= 1 || root <= M then halt("Хибна кількість у корені для широкого рангу.");
  const calculationDay = FOUNDATION_DAY;
  var gates: GateOracle;
  const year = gates.year5000(calculationDay);
  const r = sauce(calculationDay, year.openGateDay + 1);
  const monthCount = chooseMonthCount(r, year);
  const monthLengths = chooseMonthLengths(r, year, monthCount);
  var totalDays = 0;
  for days in monthLengths do totalDays += days;
  if year.number != new bigint(5000) || monthCount != 45 || totalDays != 4244 then
    halt("Змінено канонічні вхідні дані місяців року 5000.");
  const stream = askBowl(r, 4, SEAL_MONTH_WEAVING);
  const rank1 = chooseRank(stream, root);
  if rank1 < 1 || rank1 > root then halt("Канонічний вибір виходить за межі точної кількості в корені.");
  writeln("CANONICAL_BRIDGE_YEAR=", year.number);
  writeln("CANONICAL_BRIDGE_MONTH_LENGTHS=", csvLengths(monthLengths));
  writeln("CANONICAL_BRIDGE_STREAM_FIRST=", stream.first);
  writeln("CANONICAL_BRIDGE_STREAM_STEP=", stream.directionStep);
  writeln("CANONICAL_BRIDGE_SELECTED_RANK1=", rank1);
  writeln("CANONICAL_BRIDGE_STAGE6=NOT_CLAIMED");
}
