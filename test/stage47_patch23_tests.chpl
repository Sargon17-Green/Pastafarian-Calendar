use BigInteger;
use List;
use ExactMath only FOUNDATION_DAY;
use Patch18YearWalk only HistoricalGateLedger;
use Patch19GuardedYearCache only GuardedYearNumberCache;
use Discovery20OriginalTarget only requestStructure;
use Discovery23MaterializedLengths only lengthQuestion, materializeLengths;
use Patch23VirtualLengths only VirtualLegacyList, chooseLengths;
use NormativeOracle only GateOracle, chooseRank, sauce, askBowl, chooseMonthCount, BoundedCompositionCounter;

proc checkedRow(prefixText: string, const ref obtained: list(int), const ref expected: list(int),
                length: int, k: int): string {
  if obtained.size != k || expected.size != k then halt("Неправильна кількість місяців.");
  var result = prefixText;
  var total = 0;
  for j in 0..<k {
    const value = obtained[j];
    if value < 4 || value > 123 || value != expected[j] then
      halt("Віртуальний список не збігається з нормативним еталоном.");
    total += value;
    result += "|" + value:string;
  }
  if total != length then halt("Порушено довжину року.");
  return result;
}

proc main() {
  var gates: HistoricalGateLedger;
  var cache: GuardedYearNumberCache;
  var oracle: GateOracle;
  const c = FOUNDATION_DAY;
  const req = requestStructure(gates, cache, c, c);
  const y = req.payload.year;
  const standard = oracle.year5000(c);
  if req.cacheHit || y.number != 5000 || y.number != standard.number ||
     y.openGateDay != standard.openGateDay || y.closeGateDay != standard.closeGateDay ||
     y.openGateIndex != standard.openGateIndex || y.closeGateIndex != standard.closeGateIndex then
    halt("Не збігаються роки або стан кешу.");
  const question = lengthQuestion(req);
  const s = sauce(c, standard.openGateDay + 1);
  const stream = askBowl(s, 3, 31);
  if question.length != standard.closeGateDay - standard.openGateDay ||
     question.k != chooseMonthCount(s, standard) || question.first != stream.first ||
     question.step != stream.directionStep || question.length != 4244 || question.k != 45 then
    halt("Не збігається календарний запит довжин місяців.");
  writeln("REAL|", c, "|", question.length, "|", question.k, "|", question.first, "|", question.step);

  const lengths: [1..9] int = [369, 368, 367, 359, 5778, question.length, 252, 252, 3000];
  const counts: [1..9] int = [3, 3, 3, 3, 47, question.k, 3, 47, 47];
  var shortened = 0;
  var totalRows = 0;
  // Відкладаємо лише рядки звіту, щоб один лічильник на родину
  // слугував і префіксу, і новим рангам, і широкому вибору.
  var report = new list(string);
  var pickLine = "";
  for id in 1..9 {
    const length = lengths[id];
    const k = counts[id];
    var counter: BoundedCompositionCounter;
    counter.totalValue = length;
    counter.slotsTotal = k;
    counter.lo = 4;
    counter.hi = 123;
    const size = counter.countAll();
    var catalog: VirtualLegacyList;
    catalog.build(length, k);
    const listed = catalog.count();
    if listed != size || size < 1 then halt("Помилковий розмір віртуального списку.");
    if id <= 6 {
      const actual = materializeLengths(length, k);
      const truncated = size > 64;
      const amount = if truncated then 64 else size:int;
      if size < 1 || actual.exactCount != size || actual.rows.size != amount ||
         actual.truncated != truncated || truncated != (id >= 4) then
        halt("Невірна потужність родини або межа матеріалізації.");
      if truncated then shortened += 1;
      if id == 6 {
        // Нижня оцінка в один байт на запис. Пам'ять для повної родини не виділяємо.
        const budgetBytes = new bigint(1) << 32;
        if size <= (new bigint(1) << 127) || size <= budgetBytes then
          halt("Не доведено перевищення бюджету пам'яті.");
      }
      writeln("FAMILY|", id, "|", length, "|", k, "|", actual.exactCount,
              "|", actual.rows.size, "|", actual.truncated:int);
      for pos in 1..amount {
        const row = actual.rows[pos-1];
        const virtualRow = catalog.itemAt1(new bigint(pos));
        const expected = counter.unrank1(new bigint(pos));
        if row.size != k || expected.size != k || virtualRow.size != k then halt("Помилкова кількість місяців.");
        var total = 0;
        for j in 0..<k {
          if row[j] < 4 || row[j] > 123 || row[j] != expected[j] || virtualRow[j] != row[j] then
            halt("Неправильна довжина місяця або порушено лексикографічний порядок.");
          total += row[j];
        }
        if total != length then halt("Сума довжин не збігається з довжиною року.");
        write("ROW|", id, "|", pos);
        for x in row do write("|", x);
        writeln();
        totalRows += 1;
      }
    }

    report.pushBack("LIST|" + id:string + "|" + length:string + "|" + k:string + "|" + listed:string);
    for probe in 1..5 {
      var pos = new bigint(1);
      if probe == 2 then pos = if size > 65 then new bigint(65) else size;
      if probe == 3 then pos = (size + 1) / 2;
      if probe == 4 && size > 1 then pos = size - 1;
      if probe == 5 then pos = size;
      const item = catalog.itemAt1(pos);
      const expected = counter.unrank1(pos);
      report.pushBack(checkedRow("ITEM|" + id:string + "|" + pos:string, item, expected, length, k));
    }
    if id == 6 {
      const receipt = chooseLengths(req);
      const selected = chooseRank(stream, size);
      if receipt.chosenRank != selected then halt("Не збігається широкий ранг довжин місяців.");
      const expected = counter.unrank1(selected);
      pickLine = checkedRow("PICK|" + receipt.chosenRank:string, receipt.lengths, expected, length, k);
    }
  }
  if shortened != 3 || totalRows != 202 then halt("Неповні докази обмеженої матеріалізації.");
  if report.size != 54 || pickLine == "" then halt("Неповний звіт віртуального списку.");
  for line in report do writeln(line);
  writeln(pickLine);
  writeln("STAGE_47_PATCH23_GREEN");
}
