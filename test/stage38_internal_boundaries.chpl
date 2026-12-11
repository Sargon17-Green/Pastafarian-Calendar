use BigInteger;
use ExactMath only FOUNDATION_DAY;
use NormativeOracle;

config const target = 0;

proc main() {
  if target <= -15053458 || target >= -15047892 then
    halt("Ціль має бути внутрішнім днем року 5001.");
  var gates: GateOracle;
  const actual = calendarDate(gates, FOUNDATION_DAY, new bigint(target));
  if actual.yearNumber != new bigint(5001) ||
     actual.dayInCutlet < new bigint(1) || actual.dayInMonth < 1 ||
     actual.cutletName == "" || actual.monthName == "" then
    halt("Некоректний результат calendarDate.");
  writeln("DATE|", target, "|", actual.yearNumber, "|", actual.cutletName,
          "|", actual.dayInCutlet, "|", actual.monthName, "|", actual.dayInMonth);
  writeln("STAGE_38_API=PASS");
}
