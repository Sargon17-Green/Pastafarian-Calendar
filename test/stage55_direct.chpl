/* Додаткова перевірка етапу 55. Обидва шляхи обчислюються в Chapel.
   Еталон не отримує результатів виробничого маршруту і навпаки. */
use BigInteger;
use ExactMath only FOUNDATION_DAY;
use CalendarSpaghetti only FiveFields, calendarDateSpaghetti;
use Patch18YearWalk only HistoricalYear;
use Discovery26ClosedOpening only AnchoredRoute;
use Patch26OpenClosedYear only walkOpenClosed;
import NormativeOracle;

config const part = 0;

proc equalYear(const ref y: HistoricalYear, const ref r: NormativeOracle.Year): bool {
  return y.number == r.number && y.openGateIndex == r.openGateIndex &&
         y.closeGateIndex == r.closeGateIndex && y.openGateDay == r.openGateDay &&
         y.closeGateDay == r.closeGateDay;
}

proc equalFields(const ref got: FiveFields, const ref want: NormativeOracle.CalendarDateResult): bool {
  return got.yearNumber == want.yearNumber && got.cutletName == want.cutletName &&
         got.dayInCutlet == want.dayInCutlet && got.monthName == want.monthName &&
         got.dayInMonth == want.dayInMonth;
}

proc verifyComparator(const ref got: FiveFields, const ref want: NormativeOracle.CalendarDateResult) {
  for k in 1..5 {
    var damaged = got;
    select k {
      when 1 do damaged.yearNumber += 1;
      when 2 do damaged.cutletName += "!";
      when 3 do damaged.dayInCutlet += 1;
      when 4 do damaged.monthName += "!";
      when 5 do damaged.dayInMonth += 1;
    }
    if equalFields(damaged,want) then halt("Не виявлено пошкоджене поле ", k);
  }
  if !equalFields(got,want) then halt("Змінено початковий запис.");
  writeln("COMPARATOR|5");
}

// Точки стику є додатковими перевірками. Кожну з них обидва шляхи
// спочатку мусять відтворити, починаючи з року 5000.
proc seam(n: int): NormativeOracle.Year {
  select n {
    when 2500 do return new NormativeOracle.Year(new bigint(2500),-21367,-21359,
                                  new bigint(-25726182),new bigint(-25722088));
    when 1 do return new NormativeOracle.Year(new bigint(1),-42477,-42467,
                                  new bigint(-36378305),new bigint(-36373688));
    when 0 do return new NormativeOracle.Year(new bigint(0),-42487,-42477,
                                  new bigint(-36383648),new bigint(-36378305));
    when -1 do return new NormativeOracle.Year(new bigint(-1),-42495,-42487,
                                  new bigint(-36387501),new bigint(-36383648));
    otherwise do halt("Невідомий стик.");
  }
  return new NormativeOracle.Year();
}

proc resumeOracle(ref gates: NormativeOracle.GateOracle, k: int, const ref day: bigint) {
  gates.initialized = true;
  gates.minKnownGateIndex = k;
  gates.maxKnownGateIndex = k;
  gates.setGate(k,day);
}

proc compareWalk(first: bool) {
  const c = FOUNDATION_DAY;
  var gates: NormativeOracle.GateOracle;
  var route: AnchoredRoute;
  var y: HistoricalYear;
  var r: NormativeOracle.Year;
  if first {
    r = gates.year5000(c);
    y = route.beginRoute(c);
  } else {
    r = seam(2500);
    resumeOracle(gates,r.openGateIndex,r.openGateDay);
    y = new HistoricalYear(new bigint(2500),-21367,-21359,
                           new bigint(-25726182),new bigint(-25722088));
    route.calculation = c;
    route.known.add(y.number:string,y);
    route.gates.ready = true;
    route.gates.low = y.openGateIndex;
    route.gates.high = y.openGateIndex;
    route.gates.days.add(y.openGateIndex,y.openGateDay);
  }
  if !equalYear(y,r) then halt("Розбіжність початкового року.");
  const count = if first then 2500 else 2501;
  const start = if first then 5000 else 2500;
  for j in 1..count {
    const w = walkOpenClosed(route,y,y.openGateDay);
    const prior = gates.previousYear(c,r);
    if w.previousCalls != 1 || w.nextCalls != 0 || w.year.number != start-j ||
       !equalYear(w.year,prior) || prior.closeGateDay != r.openGateDay ||
       prior.closeGateIndex != r.openGateIndex then halt("Розбіжність на переході ",j);
    y = w.year;
    r = prior;
    if (start-j == 2500 || start-j <= 1) && !equalYear(y,seam(start-j)) then
      halt("Не підтверджено стик року ",start-j);
    writeln("YEAR|",y.number,"|",y.openGateIndex,"|",y.closeGateIndex,"|",
            y.openGateDay,"|",y.closeGateDay);
  }
}

proc compareGroup(const ref c: bigint, const ref ids: [?D] int,
                  const ref days: [D] int, distant: bool) throws {
  var gates: NormativeOracle.GateOracle;
  var y: NormativeOracle.Year;
  if distant {
    y = seam(102-ids[D.low]);
    // Відтворюємо всі внутрішні ворота за їхніми від’ємними індексами.
    resumeOracle(gates,y.closeGateIndex,y.closeGateDay);
    if gates.ensureGateIndex(y.openGateIndex) != y.openGateDay then
      halt("Не збігаються межі далекого року.");
  } else {
    y = gates.findTargetYear(c,new bigint(days[D.low]));
  }
  const shape = NormativeOracle.buildYearStructure(gates,c,y);
  for i in D {
    const t = new bigint(days[i]);
    if t <= y.openGateDay || t > y.closeGateDay then halt("Хибна група дат.");
    const wanted = NormativeOracle.calendarDateFromStructure(y,shape,t);
    const got = calendarDateSpaghetti(c,t);
    if !equalFields(got,wanted) then halt("Розбіжність п’яти полів для проби ",ids[i]);
    if ids[i] == 1 then verifyComparator(got,wanted);
    writeln("DATE|",ids[i],"|",c,"|",t,"|",got.yearNumber,"|",got.cutletName,
            "|",got.dayInCutlet,"|",got.monthName,"|",got.dayInMonth);
  }
}

// Тільки дві незавершені проби. Еталон і публічна функція не мають
// спільного змінного стану. Порівнюємо після завершення обох завдань.
proc parallelClosing(id: int, rawDay: int) throws {
  var wanted: NormativeOracle.CalendarDateResult;
  var got: FiveFields;
  cobegin with (ref wanted, ref got) {
    {
      var gates: NormativeOracle.GateOracle;
      const c = FOUNDATION_DAY;
      const t = new bigint(rawDay);
      const y = seam(102-id);
      resumeOracle(gates,y.closeGateIndex,y.closeGateDay);
      if gates.ensureGateIndex(y.openGateIndex) != y.openGateDay ||
         t <= y.openGateDay || t != y.closeGateDay then
        halt("Не збігаються межі або день закриття.");
      const shape = NormativeOracle.buildYearStructure(gates,c,y);
      wanted = NormativeOracle.calendarDateFromStructure(y,shape,t);
    }
    {
      const c = FOUNDATION_DAY;
      const t = new bigint(rawDay);
      got = try! calendarDateSpaghetti(c,t);
    }
  }
  if !equalFields(got,wanted) then halt("Розбіжність п’яти полів для проби ",id);
  writeln("DATE|",id,"|",FOUNDATION_DAY,"|",rawDay,"|",got.yearNumber,"|",got.cutletName,
          "|",got.dayInCutlet,"|",got.monthName,"|",got.dayInMonth);
}

proc main() throws {
  const c = FOUNDATION_DAY;
  select part {
    when 1 do compareWalk(true);
    when 2 do compareWalk(false);
    when 3 do compareGroup(c,[1,6,7,8,9,99],
      [-15055671,-15055672,-15055670,-15057702,-15053459,-15055671],false);
    when 4 do compareGroup(c,[2,10],[-15057703,-15057704],false);
    when 5 do compareGroup(c,[3,11],[-15053458,-15047892],false);
    when 6 do compareGroup(c+1,[4],[-15055672],false);
    when 7 do compareGroup(c-1,[5],[-15055670],false);
    when 8 do compareGroup(c,[101],[-36373688],true);
    when 9 do parallelClosing(102,-36378305);
    when 10 do parallelClosing(103,-36383648);
    otherwise do halt("Вкажіть номер частини від 1 до 10.");
  }
  writeln("DIRECT|",part,"|PASS");
}
