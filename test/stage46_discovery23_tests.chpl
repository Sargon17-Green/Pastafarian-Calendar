use BigInteger;
use List;
use ExactMath only FOUNDATION_DAY;
use Patch18YearWalk only HistoricalGateLedger;
use Patch19GuardedYearCache only GuardedYearNumberCache;
use Discovery20OriginalTarget only requestStructure;
use Discovery23MaterializedLengths only lengthQuestion, materializeLengths;
use NormativeOracle only GateOracle, sauce, askBowl, chooseMonthCount, BoundedCompositionCounter;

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

  const lengths: [1..6] int = [369, 368, 367, 359, 5778, question.length];
  const counts: [1..6] int = [3, 3, 3, 3, 47, question.k];
  var shortened = 0;
  var totalRows = 0;
  for id in 1..6 {
    const length = lengths[id];
    const k = counts[id];
    const actual = materializeLengths(length, k);
    var counter: BoundedCompositionCounter;
    counter.totalValue = length;
    counter.slotsTotal = k;
    counter.lo = 4;
    counter.hi = 123;
    const size = counter.countAll();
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
      const expected = counter.unrank1(new bigint(pos));
      if row.size != k || expected.size != k then halt("Помилкова кількість місяців.");
      var total = 0;
      for j in 0..<k {
        if row[j] < 4 || row[j] > 123 || row[j] != expected[j] then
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
  if shortened != 3 || totalRows != 202 then halt("Неповні докази обмеженої матеріалізації.");
  writeln("STAGE_46_DISCOVERY23_EXPECTED_RED");
}
