use BigInteger;
use Patch25OccurrenceDay only occurrenceDay;
use ExactMath only FOUNDATION_DAY;
use Patch18YearWalk only HistoricalGateLedger;
use Patch19GuardedYearCache only GuardedYearNumberCache;
use Discovery20OriginalTarget only requestStructure;
use Discovery25ContiguousDay only buildWovenCalendar, oldContiguousMonthDayGuess;

proc main() {
  var gates: HistoricalGateLedger;
  var cache: GuardedYearNumberCache;
  const req = requestStructure(gates,cache,FOUNDATION_DAY,FOUNDATION_DAY);
  const calendar = buildWovenCalendar(req);
  if calendar.yearFirstDay != -15057702 || calendar.months.size != 4244 ||
     calendar.lengths.size != 45 then halt("Змінилися межі плетіння.");
  var seen: [1..45] int;
  var wrong = 0;
  for i in 1..4244 {
    const t = calendar.yearFirstDay + (i-1);
    const id = calendar.months[i-1];
    if id < 1 || id > 45 then halt("Невідомий місяць.");
    seen[id] += 1;
    const old = oldContiguousMonthDayGuess(calendar,t);
    if old != i || (old == seen[id]) != (i == 1) then halt("Несподівана оцінка дня.");
    if old != seen[id] then wrong += 1;
    const got = occurrenceDay(calendar,t);
    if got.monthId != id || got.oldGuess != old || got.dayInMonth != seen[id] then
      halt("День місяця не відповідає кількості появ.");
    writeln("DAY|",i,"|",t,"|",id,"|",old,"|",seen[id],"|",got.dayInMonth);
  }
  for i in 1..45 do if seen[i] != calendar.lengths[i-1] then halt("Кратність змінилася.");
  if wrong != 4243 then halt("Не підтверджено історичної розбіжності.");
  writeln("STAGE_51_PATCH25_GREEN");
}
