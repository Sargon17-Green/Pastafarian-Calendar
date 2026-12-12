use BigInteger;
use List;
use ExactMath only FOUNDATION_DAY, M;
use Patch18YearWalk only HistoricalGateLedger;
use Patch19GuardedYearCache only GuardedYearNumberCache;
use Discovery20OriginalTarget only requestStructure;
use Discovery24DailyMonth only legacyChooseEachDaySeparately, discoverWeaving;
use Patch24LegalWeaving only WeavingReceipt, repairWeaving;
use NormativeOracle only GateOracle, sauce, askBowl, chooseMonthCount, chooseMonthLengths,
                         WeavingCounter, AnswerStream, chooseRank;

proc checkWord(const ref lengths: list(int), const ref word: list(int),
               out firstOK: bool, out lastOK: bool) {
  const k = lengths.size;
  var firstPos, lastPos, counts: [1..k] int;
  var pos = 0;
  for month in word {
    if month < 1 || month > k then halt("Індекс місяця поза родиною.");
    pos += 1;
    if counts[month] == 0 then firstPos[month] = pos;
    counts[month] += 1;
    lastPos[month] = pos;
  }
  firstOK = true;
  lastOK = true;
  for month in 1..k {
    if lengths[month-1] < 4 || lengths[month-1] > 123 || counts[month] != lengths[month-1] then
      halt("Не збігається кратність місяця.");
    if month > 1 {
      if firstPos[month-1] >= firstPos[month] then firstOK = false;
      if lastPos[month-1] >= lastPos[month] then lastOK = false;
    }
  }
}

proc emitOld(id: int, const ref lengths: list(int), const ref first: bigint,
             step: int, const ref word: list(int)) {
  var firstOK, lastOK: bool;
  checkWord(lengths, word, firstOK, lastOK);
  if firstOK != (id == 1 || id == 3) || lastOK != (id <= 3) then
    halt("Не відтворено очікуваний порядок перших і останніх появ.");
  write("INPUT|", id, "|", first, "|", step);
  for x in lengths do write("|", x);
  writeln();
  write("OLD");
  for month in word do write("|", month);
  writeln();
  writeln("ORDER|", firstOK:int, "|", lastOK:int);
}

proc sameWord(const ref a: list(int), const ref b: list(int)): bool {
  if a.size != b.size then return false;
  for j in 0..<a.size do if a[j] != b[j] then return false;
  return true;
}

proc checkPatch(const ref lengths: list(int), const ref old: list(int),
                const ref receipt: WeavingReceipt, reuse: bool) {
  if receipt.familySize < 1 || receipt.chosenRank < 1 || receipt.chosenRank > receipt.familySize then
    halt("Некоректний ранг виправленого шитва.");
  if !sameWord(receipt.ghost, old) || receipt.usedOld != reuse || sameWord(receipt.word, old) != reuse then
    halt("Не підтверджено збереження старого шитва або умову його використання.");
  var firstOK, lastOK: bool;
  checkWord(lengths, receipt.word, firstOK, lastOK);
  if !firstOK || !lastOK then halt("Порушено порядок перших або останніх появ.");
}

proc emitPatch(id: int, const ref receipt: WeavingReceipt) {
  write("PATCH|", id, "|", receipt.familySize, "|", receipt.chosenRank, "|", receipt.usedOld:int);
  for month in receipt.word do write("|", month);
  writeln();
}

proc testControl() {
  var lengths = new list(int);
  lengths.pushBack(4);
  const first = new bigint(1);
  const old = legacyChooseEachDaySeparately(lengths, first, 1);
  const receipt = repairWeaving(lengths, first, 1);
  checkPatch(lengths, old, receipt, true);
  if receipt.familySize != 1 || receipt.chosenRank != 1 then halt("Не підтверджено єдине шитво.");
  write("CONTROL|", receipt.usedOld:int);
  for month in receipt.word do write("|", month);
  writeln();
}

proc testSmall(ref reports: [1..6] WeavingReceipt) {
  const a: [1..6] int = [4, 4, 4, 6, 4, 4];
  const b: [1..6] int = [4, 4, 5, 4, 4, 5];
  const d: [1..6] int = [4, 4, 6, 5, 4, 4];
  const steps: [1..6] int = [1, -1, 1, -1, 1, -1];
  var different = 0;
  for id in 1..6 {
    var lengths = new list(int);
    lengths.pushBack(a[id]);
    lengths.pushBack(b[id]);
    lengths.pushBack(d[id]);
    if id == 5 then lengths.pushBack(4);
    var first = new bigint(1);
    if id == 3 then first = M;
    if id == 4 then first = M - 1;
    if id == 5 then first = new bigint(7);
    if id == 6 then first = new bigint(3);
    const step = steps[id];
    const old = legacyChooseEachDaySeparately(lengths, first, step);
    emitOld(id, lengths, first, step, old);

    var counter: WeavingCounter;
    counter.lengths = lengths;
    const size = counter.countAll();
    const stream = new AnswerStream(first, step);
    const selected = chooseRank(stream, size);
    const expected = counter.unrank1(selected);
    var firstOK, lastOK: bool;
    checkWord(lengths, expected, firstOK, lastOK);
    if !firstOK || !lastOK || old.size != expected.size then halt("Помилка еталонного шитва.");
    var differs = false;
    for j in 0..<old.size do if old[j] != expected[j] then differs = true;
    if differs then different += 1;
    write("REF|", size, "|", selected);
    for month in expected do write("|", month);
    writeln();

    reports[id] = repairWeaving(lengths, first, step);
    checkPatch(lengths, old, reports[id], false);
    if reports[id].familySize != size || reports[id].chosenRank != selected ||
       !sameWord(reports[id].word, expected) then halt("Не збігається еталон малих родин.");

  }
  if different != 6 then halt("Не підтверджено розбіжності малих прикладів.");
}

proc main() {
  var reports: [1..6] WeavingReceipt;
  testSmall(reports);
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
  const actual = discoverWeaving(req);
  const s = sauce(c, standard.openGateDay + 1);
  const stream = askBowl(s, 4, 32);
  const k = chooseMonthCount(s, standard);
  const lengths = chooseMonthLengths(s, standard, k);
  if k != 45 || lengths.size != k || actual.lengths.size != k || actual.word.size != 4244 ||
     actual.first != stream.first || actual.step != stream.directionStep then
    halt("Не збігаються параметри шитва року 5000.");
  for j in 0..<k do if actual.lengths[j] != lengths[j] then halt("Не збігаються довжини місяців.");
  emitOld(7, actual.lengths, actual.first, actual.step, actual.word);
  // Перша поява мусить належати першому місяцю. Цього досить для спростування
  // старого шитва без побудови простору всіх станів реального року.
  if actual.word[0] != 18 then halt("Не підтверджено порушення першої появи в році 5000.");
  const receipt = repairWeaving(actual.lengths, actual.first, actual.step);
  checkPatch(actual.lengths, actual.word, receipt, false);
  // Розрядність зафіксовано в weaving_production_reference.json. Повні хеші
  // потужності, рангу з нуля й слова незалежно перевіряє аудитор журналу.
  const minimum = new bigint(1) << 22469;
  if receipt.familySize < minimum || receipt.familySize >= (minimum << 1) then
    halt("Не збігається розрядність кількості шитв реального року.");
  for id in 1..6 do emitPatch(id, reports[id]);
  emitPatch(7, receipt);
  testControl();
  writeln("STAGE_49_PATCH24_GREEN");
}
