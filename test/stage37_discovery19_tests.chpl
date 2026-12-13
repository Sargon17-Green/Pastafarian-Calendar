use BigInteger;
use IO;
use List;
use Time;
use ExactMath only FOUNDATION_DAY;
use NormativeOracle;

config const mode = "structure";

var checks = 0;
var failures = 0;

proc check(condition: bool, description: string) {
  checks += 1;
  if !condition {
    failures += 1;
    writeln("STAGE_37_FAIL=", description);
  }
}

proc csv(const ref values: list(int)): string {
  var result = "";
  for value in values {
    if result != "" then result += ",";
    result += value:string;
  }
  return result;
}

proc main() {
  if mode != "structure" && mode != "api-first" && mode != "api-last" then
    halt("Непідтримуваний режим Stage37 — ", mode);

  const calculationDay = FOUNDATION_DAY;
  var selectionGates: GateOracle;
  const baseYear = selectionGates.year5000(calculationDay);
  const nextYear = selectionGates.nextYear(calculationDay, baseYear);
  const firstDay = nextYear.openGateDay + new bigint(1);
  const lastDay = nextYear.closeGateDay;

  check(baseYear.number == new bigint(5000), "Базовий рік дорівнює 5000");
  check(nextYear.number == new bigint(5001), "Наступний рік дорівнює 5001");
  check(nextYear.openGateIndex == 4 && nextYear.closeGateIndex == 14,
        "Індекси воріт року 5001 відповідають прийнятому запису Stage36");
  check(nextYear.openGateDay == new bigint(-15053459),
        "Початкові ворота року 5001 відповідають прийнятому запису Stage36");
  check(nextYear.closeGateDay == new bigint(-15047892),
        "Кінцеві ворота року 5001 відповідають прийнятому запису Stage36");
  check(firstDay == new bigint(-15053458),
        "Перший день року 5001 відповідає прийнятому запису Stage36");
  check(lastDay == new bigint(-15047892),
        "Останній день року 5001 збігається з днем закриття й належить до цього року");
  check(firstDay <= lastDay, "Інтервал днів року 5001 непорожній");

  if mode == "structure" {
    writeln("YEAR_5001_STRUCTURE_BEGIN");
    try! stdout.flush();

    var structureTimer: stopwatch;
    structureTimer.start();
    const structure = buildYearStructure(selectionGates, calculationDay, nextYear);
    structureTimer.stop();

    const yearLength = (lastDay - nextYear.openGateDay):int;
    const gateGapCount = nextYear.closeGateIndex - nextYear.openGateIndex;

    check(structure.cutletCount >= 6 && structure.cutletCount <= 17,
          "Кількість котлет у межах 6..17");
    check(structure.cutletPartition.size == structure.cutletCount,
          "Кількість частин розбиття на котлети збігається");
    check(structure.cutletNameIndices.size == structure.cutletCount,
          "Кількість назв котлет збігається");
    check(structure.cutlets.size == structure.cutletCount,
          "Кількість побудованих котлет збігається");
    check(structure.monthCount >= 3 && structure.monthCount <= 47,
          "Кількість місяців у межах 3..47");
    check(structure.monthLengths.size == structure.monthCount,
          "Кількість довжин місяців збігається");
    check(structure.monthNameIndices.size == structure.monthCount,
          "Кількість назв місяців збігається");
    check(structure.monthWeaving.size == yearLength,
          "Плетіння місяців охоплює весь рік");

    var monthLengthSum = 0;
    for length in structure.monthLengths {
      check(length >= 4 && length <= 123, "Довжина місяця в межах 4..123");
      monthLengthSum += length;
    }
    check(monthLengthSum == yearLength, "Сума довжин місяців дорівнює довжині року");

    for monthId in 1..structure.monthCount {
      var occurrences = 0;
      for id in structure.monthWeaving do
        if id == monthId then occurrences += 1;
      check(occurrences == structure.monthLengths[monthId - 1],
            "Кількість появ місяця у плетінні відповідає довжині місяця");
    }

    for id in structure.monthWeaving do
      check(id >= 1 && id <= structure.monthCount,
            "Ідентифікатор місяця у плетінні в допустимих межах");

    var partitionSum = 0;
    for part in structure.cutletPartition {
      check(part >= 1, "Розміри частин розбиття на котлети додатні");
      partitionSum += part;
    }
    check(partitionSum == gateGapCount,
          "Розбиття на котлети охоплює всі проміжки між воротами року");

    for i in 0..<structure.cutletNameIndices.size {
      const nameIndex = structure.cutletNameIndices[i];
      check(nameIndex >= 1 && nameIndex <= 17,
            "Канонічний індекс назви котлети в допустимих межах");
      for j in 0..<i do
        check(nameIndex != structure.cutletNameIndices[j],
              "Канонічні назви котлет не повторюються");
    }

    for i in 0..<structure.monthNameIndices.size {
      const nameIndex = structure.monthNameIndices[i];
      check(nameIndex >= 1 && nameIndex <= 47,
            "Канонічний індекс назви місяця в допустимих межах");
      for j in 0..<i do
        check(nameIndex != structure.monthNameIndices[j],
              "Канонічні назви місяців не повторюються");
    }

    for gateIndex in nextYear.openGateIndex..<nextYear.closeGateIndex do
      check(selectionGates.ensureGateIndex(gateIndex) <
            selectionGates.ensureGateIndex(gateIndex + 1),
            "Дні воріт року строго зростають");

    writeln("YEAR_5001_NUMBER=", nextYear.number);
    writeln("YEAR_5001_OPEN_INDEX=", nextYear.openGateIndex);
    writeln("YEAR_5001_CLOSE_INDEX=", nextYear.closeGateIndex);
    writeln("YEAR_5001_OPEN_DAY=", nextYear.openGateDay);
    writeln("YEAR_5001_CLOSE_DAY=", nextYear.closeGateDay);
    writeln("YEAR_5001_FIRST_DAY=", firstDay);
    writeln("YEAR_5001_LAST_DAY=", lastDay);
    writeln("YEAR_5001_YEAR_LENGTH=", yearLength);
    writeln("YEAR_5001_GATE_GAPS=", gateGapCount);
    writeln("YEAR_5001_CUTLET_COUNT=", structure.cutletCount);
    writeln("YEAR_5001_CUTLET_PARTITION=", csv(structure.cutletPartition));
    writeln("YEAR_5001_CUTLET_NAME_INDICES=", csv(structure.cutletNameIndices));
    writeln("YEAR_5001_MONTH_COUNT=", structure.monthCount);
    writeln("YEAR_5001_MONTH_LENGTHS=", csv(structure.monthLengths));
    writeln("YEAR_5001_MONTH_WEAVING=", csv(structure.monthWeaving));
    writeln("YEAR_5001_MONTH_NAME_INDICES=", csv(structure.monthNameIndices));
    for gateIndex in nextYear.openGateIndex..nextYear.closeGateIndex do
      writeln("GATE|", gateIndex, "|", selectionGates.ensureGateIndex(gateIndex));
    writeln("YEAR_5001_STRUCTURE_SECONDS=", structureTimer.elapsed());
    writeln("YEAR_5001_STRUCTURE_CHECKS=", checks);
    writeln("YEAR_5001_STRUCTURE_FAILURES=", failures);
    try! stdout.flush();

    if failures != 0 then halt("Перевірки структури на Stage37 не пройдено.");
    writeln("YEAR_5001_STRUCTURE_RESULT=PASS");
    return;
  }

  const targetDay = if mode == "api-first" then firstDay else lastDay;
  var apiGates: GateOracle;
  writeln("YEAR_5001_API_BEGIN|", mode);
  writeln("YEAR_5001_API_TARGET_DAY=", targetDay);
  try! stdout.flush();

  var apiTimer: stopwatch;
  apiTimer.start();
  const actual = calendarDate(apiGates, calculationDay, targetDay);
  apiTimer.stop();

  check(actual.yearNumber == nextYear.number,
        "calendarDate відносить цільовий день до року 5001");
  check(actual.cutletName != "", "calendarDate повертає назву котлети");
  check(actual.monthName != "", "calendarDate повертає назву місяця");
  check(actual.dayInCutlet >= new bigint(1),
        "Номер дня котлети в calendarDate додатний");
  check(actual.dayInMonth >= 1,
        "Номер дня місяця в calendarDate додатний");
  if mode == "api-first" then
    check(actual.dayInCutlet == new bigint(1) && actual.dayInMonth == 1,
          "У перший день року номер дня котлети й місяця дорівнює одиниці");

  writeln("YEAR_5001_API_MODE=", mode);
  writeln("YEAR_5001_API_ACTUAL_YEAR_NUMBER=", actual.yearNumber);
  writeln("YEAR_5001_API_ACTUAL_CUTLET_NAME=", actual.cutletName);
  writeln("YEAR_5001_API_ACTUAL_DAY_IN_CUTLET=", actual.dayInCutlet);
  writeln("YEAR_5001_API_ACTUAL_MONTH_NAME=", actual.monthName);
  writeln("YEAR_5001_API_ACTUAL_DAY_IN_MONTH=", actual.dayInMonth);
  writeln("YEAR_5001_API_SECONDS=", apiTimer.elapsed());
  writeln("YEAR_5001_API_CHECKS=", checks);
  writeln("YEAR_5001_API_FAILURES=", failures);
  try! stdout.flush();

  if failures != 0 then halt("Перевірки API calendarDate на Stage37 не пройдено.");
  writeln("YEAR_5001_API_RESULT=PASS");
}