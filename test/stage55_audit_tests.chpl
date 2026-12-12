use BigInteger;
use ExactMath only FOUNDATION_DAY;
use Patch18YearWalk;
use Discovery26ClosedOpening only AnchoredRoute;
use Patch26OpenClosedYear only walkOpenClosed;
use CalendarSpaghetti;
use AuditReliability;
use AuditPrimitives;
use AuditStructure;

config const probe = 0;
config const firstYear = 5000;
config const gateLeft = 0;
config const gateRight = 0;
config const dayLeft = 0;
config const dayRight = 0;
config const steps = 0;

proc auditWalk() {
  var route: AnchoredRoute;
  var y: HistoricalYear;
  if firstYear == 5000 {
    y = route.beginRoute(FOUNDATION_DAY);
  } else {
    // Відновлюємо рівно останню природну межу попередньої частини.
    // Під час обходу назад запитів вище цієї межі немає.
    y = new HistoricalYear(new bigint(firstYear),gateLeft,gateRight,
                           new bigint(dayLeft),new bigint(dayRight));
    checkInterval(y);
    route.calculation = FOUNDATION_DAY;
    route.known.add(y.number:string,y);
    route.gates.ready = true;
    route.gates.low = gateLeft;
    route.gates.high = gateLeft;
    route.gates.days.add(gateLeft,y.openGateDay);
  }
  for j in 1..steps {
    const w = walkOpenClosed(route,y,y.openGateDay);
    if w.previousCalls != 1 || w.nextCalls != 0 || w.year.number != firstYear-j then
      halt("Не підтверджено крок назад.");
    y = w.year;
    writeln("YEAR|",y.number,"|",y.openGateIndex,"|",y.closeGateIndex,"|",
            y.openGateDay,"|",y.closeGateDay);
  }
}

proc main() throws {
  select probe {
    when 1 do auditPrimitives();
    when 2 do auditStructure();
    when 3 do auditReliability();
    when 4 do auditCatalog();
    when 5 do auditWalk();
    when 101,102,103 {
      const t = new bigint(if probe == 101 then -36373688 else if probe == 102 then -36378305 else -36383648);
      const d = calendarDateSpaghetti(FOUNDATION_DAY,t);
      if d.yearNumber != 102-probe then halt("Помилковий далекий рік.");
      emitDate(probe,FOUNDATION_DAY,t,d);
    }
    otherwise do halt("Невідомий номер перевірки.");
  }
}
