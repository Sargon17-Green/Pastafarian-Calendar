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
    halt("Unsupported Stage37 mode: ", mode);

  const calculationDay = FOUNDATION_DAY;
  var selectionGates: GateOracle;
  const baseYear = selectionGates.year5000(calculationDay);
  const nextYear = selectionGates.nextYear(calculationDay, baseYear);
  const firstDay = nextYear.openGateDay + new bigint(1);
  const lastDay = nextYear.closeGateDay;

  check(baseYear.number == new bigint(5000), "base year is 5000");
  check(nextYear.number == new bigint(5001), "next year is 5001");
  check(nextYear.openGateIndex == 4 && nextYear.closeGateIndex == 14,
        "year 5001 gate indices match the accepted Stage36 receipt");
  check(nextYear.openGateDay == new bigint(-15053459),
        "year 5001 opening gate matches the accepted Stage36 receipt");
  check(nextYear.closeGateDay == new bigint(-15047892),
        "year 5001 closing gate matches the accepted Stage36 receipt");
  check(firstDay == new bigint(-15053458),
        "year 5001 first day matches the accepted Stage36 receipt");
  check(lastDay == new bigint(-15047892),
        "year 5001 last day is its inclusive closing gate");
  check(firstDay <= lastDay, "year 5001 has a nonempty day interval");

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
          "cutlet count is within 6..17");
    check(structure.cutletPartition.size == structure.cutletCount,
          "cutlet partition count matches");
    check(structure.cutletNameIndices.size == structure.cutletCount,
          "cutlet name count matches");
    check(structure.cutlets.size == structure.cutletCount,
          "materialized cutlet count matches");
    check(structure.monthCount >= 3 && structure.monthCount <= 47,
          "month count is within 3..47");
    check(structure.monthLengths.size == structure.monthCount,
          "month length count matches");
    check(structure.monthNameIndices.size == structure.monthCount,
          "month name count matches");
    check(structure.monthWeaving.size == yearLength,
          "month weaving spans the entire year");

    var monthLengthSum = 0;
    for length in structure.monthLengths {
      check(length >= 4 && length <= 123, "month length is within 4..123");
      monthLengthSum += length;
    }
    check(monthLengthSum == yearLength, "month lengths sum to year length");

    for monthId in 1..structure.monthCount {
      var occurrences = 0;
      for id in structure.monthWeaving do
        if id == monthId then occurrences += 1;
      check(occurrences == structure.monthLengths[monthId - 1],
            "month weaving frequency matches month length");
    }

    for id in structure.monthWeaving do
      check(id >= 1 && id <= structure.monthCount,
            "month weaving ID is in range");

    var partitionSum = 0;
    for part in structure.cutletPartition {
      check(part >= 1, "cutlet partition parts are positive");
      partitionSum += part;
    }
    check(partitionSum == gateGapCount,
          "cutlet partition spans all year gate gaps");

    for i in 0..<structure.cutletNameIndices.size {
      const nameIndex = structure.cutletNameIndices[i];
      check(nameIndex >= 1 && nameIndex <= 17,
            "cutlet canonical name index is in range");
      for j in 0..<i do
        check(nameIndex != structure.cutletNameIndices[j],
              "cutlet canonical names are distinct");
    }

    for i in 0..<structure.monthNameIndices.size {
      const nameIndex = structure.monthNameIndices[i];
      check(nameIndex >= 1 && nameIndex <= 47,
            "month canonical name index is in range");
      for j in 0..<i do
        check(nameIndex != structure.monthNameIndices[j],
              "month canonical names are distinct");
    }

    for gateIndex in nextYear.openGateIndex..<nextYear.closeGateIndex do
      check(selectionGates.ensureGateIndex(gateIndex) <
            selectionGates.ensureGateIndex(gateIndex + 1),
            "year gate days strictly increase");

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

    if failures != 0 then halt("Stage37 structure checks failed.");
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
        "calendarDate resolves target to year 5001");
  check(actual.cutletName != "", "calendarDate returns a cutlet name");
  check(actual.monthName != "", "calendarDate returns a month name");
  check(actual.dayInCutlet >= new bigint(1),
        "calendarDate cutlet day is positive");
  check(actual.dayInMonth >= 1,
        "calendarDate month day is positive");
  if mode == "api-first" then
    check(actual.dayInCutlet == new bigint(1) && actual.dayInMonth == 1,
          "first day of year starts at cutlet day one and month day one");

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

  if failures != 0 then halt("Stage37 calendarDate API checks failed.");
  writeln("YEAR_5001_API_RESULT=PASS");
}