use BigInteger;
use IO;
use Time;
use ExactMath only FOUNDATION_DAY;
use NormativeOracle;

var checks = 0;
var failures = 0;

proc check(condition: bool, description: string) {
  checks += 1;
  if !condition {
    failures += 1;
    writeln("YEAR_BOUNDARY_API_FAIL=", description);
  }
}

proc main() {
  const calculationDay = FOUNDATION_DAY;
  var gates: GateOracle;
  const expectedYear = gates.year5000(calculationDay);
  const firstDay = expectedYear.openGateDay + 1;

  // Окремий діагностичний екземпляр воріт зберігає початковий стан кешу API.
  // Так відокремлюємо пошук цільового року від витратної побудови повної структури.
  {
    var diagnosticGates: GateOracle;
    const diagnosticAnchor = diagnosticGates.year5000(calculationDay);
    writeln("YEAR_BOUNDARY_API_FIND_TARGET_YEAR_BEGIN");
    try! stdout.flush();
    var lookupTimer: stopwatch;
    lookupTimer.start();
    const resolved = diagnosticGates.findTargetYear(calculationDay, firstDay);
    lookupTimer.stop();
    writeln("YEAR_BOUNDARY_API_FIND_TARGET_YEAR_END");
    writeln("YEAR_BOUNDARY_API_FIND_TARGET_YEAR_SECONDS=", lookupTimer.elapsed());
    check(diagnosticAnchor.number == expectedYear.number &&
          diagnosticAnchor.openGateDay == expectedYear.openGateDay &&
          diagnosticAnchor.closeGateDay == expectedYear.closeGateDay,
          "Діагностичний якір збігається з початковим");
    check(resolved.number == expectedYear.number &&
          resolved.openGateDay == expectedYear.openGateDay &&
          resolved.closeGateDay == expectedYear.closeGateDay,
          "Окремий пошук цільового року дає межі year5000");
    try! stdout.flush();
    if failures != 0 then halt("Не пройдено окрему перевірку цільового року.");
  }

  writeln("YEAR_BOUNDARY_CALENDAR_DATE_API_BEGIN");
  writeln("YEAR_BOUNDARY_API_TARGET_DAY=", firstDay);
  try! stdout.flush();

  var apiTimer: stopwatch;
  apiTimer.start();
  const actual = calendarDate(gates, calculationDay, firstDay);
  apiTimer.stop();

  writeln("YEAR_BOUNDARY_CALENDAR_DATE_API_END");
  writeln("YEAR_BOUNDARY_API_SECONDS=", apiTimer.elapsed());
  writeln("YEAR_BOUNDARY_API_ACTUAL_YEAR_NUMBER=", actual.yearNumber);
  writeln("YEAR_BOUNDARY_API_ACTUAL_CUTLET_NAME=", actual.cutletName);
  writeln("YEAR_BOUNDARY_API_ACTUAL_DAY_IN_CUTLET=", actual.dayInCutlet);
  writeln("YEAR_BOUNDARY_API_ACTUAL_MONTH_NAME=", actual.monthName);
  writeln("YEAR_BOUNDARY_API_ACTUAL_DAY_IN_MONTH=", actual.dayInMonth);

  check(actual.yearNumber == expectedYear.number,
        "calendarDate визначає той самий рік, що й year5000");
  check(actual.dayInCutlet == 1,
        "У перший день року номер дня котлети дорівнює одиниці");
  check(actual.dayInMonth == 1,
        "У перший день року номер дня місяця дорівнює одиниці");
  check(actual.cutletName != "",
        "calendarDate повертає непорожню українську назву котлети");
  check(actual.monthName != "",
        "calendarDate повертає непорожню українську назву місяця");

  writeln("YEAR_BOUNDARY_API_CHECKS=", checks);
  writeln("YEAR_BOUNDARY_API_FAILURES=", failures);
  if failures != 0 then halt("Не пройдено перевірку API calendarDate з увімкненим контролем.");
  writeln("YEAR_BOUNDARY_CALENDAR_DATE_API_RESULT=PASS");
}
