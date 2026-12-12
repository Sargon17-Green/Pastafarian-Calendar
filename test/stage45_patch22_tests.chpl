use BigInteger;
use List;
use Patch22DistinctNames only namesAt, patchedNames, NameDetour;
use ExactMath only fallingFactorialBig;
use Patch18YearWalk only HistoricalGateLedger;
use Patch19GuardedYearCache only GuardedYearNumberCache;
use Discovery20OriginalTarget only requestStructure;
use Discovery22RepeatedNames only discoverNames, legacyNameRowWithRepeats;
use NormativeOracle only GateOracle, sauce, askBowl, chooseRank, chooseCutletCount,
                         chooseMonthCount, chooseCutletNameIndices, chooseMonthNameIndices,
                         unrankDistinctNameIndices;

proc hasRepeatedName(const ref row: list(int), n: int, k: int): bool {
  if row.size != k then halt("Не збігається кількість назв.");
  var seen: [1..n] bool;
  var repeated = false;
  for id in row {
    if id < 1 || id > n then halt("Індекс назви поза каталогом.");
    if seen[id] then repeated = true;
    seen[id] = true;
  }
  return repeated;
}

proc sameNames(const ref a: list(int), const ref b: list(int)): bool {
  if a.size != b.size then return false;
  for j in 0..<a.size do if a[j] != b[j] then return false;
  return true;
}

proc emitNames(tag: string, const ref row: list(int)) {
  write(tag);
  for id in row do write("|", id);
  writeln();
}

proc checkPatch(const ref receipt: NameDetour, const ref old: list(int), const ref expected: list(int)) {
  if !sameNames(receipt.names,expected) || receipt.usedOld != sameNames(old,expected) then
    halt("Хибний обхід генератора з повторами.");
  write("PATCH|",receipt.usedOld:int);
  for id in receipt.names do write("|",id);
  writeln();
}

proc testSmall() {
  var total = 0;
  var same = 0;
  var weighted = 0;
  for n in 1..6 {
    for k in 1..n {
      const count = fallingFactorialBig(n,k):int;
      for r in 1..count {
        const pos = new bigint(r);
        const prior = legacyNameRowWithRepeats(n,k,pos);
        const fixed = namesAt(n,k,pos);
        const expected = unrankDistinctNameIndices(n,k,pos);
        if !sameNames(fixed.names,expected) || fixed.usedOld != sameNames(prior,expected) then
          halt("Розбіжність у повному малому переборі.");
        if fixed.usedOld then same += 1;
        for j in 0..<k do weighted += (j+1)*r*fixed.names[j];
        total += 1;
      }
    }
  }
  writeln("SMALL|",total,"|",same,"|",weighted);
}

proc main() {
  var gates: HistoricalGateLedger;
  var cache: GuardedYearNumberCache;
  var oracle: GateOracle;
  var repeatedRows = 0;
  var differences = 0;
  var controls = 0;
  const dates: [1..9] int = [-15055671, -15055326, -15056615, -15053677, -15057703,
                            -15052605, -15051795, -15055670, -15055672];
  const catalogs: [1..2] int = [17, 47];
  for i in 1..9 {
    const c = new bigint(dates[i]);
    const req = requestStructure(gates, cache, c, c);
    const y = req.payload.year;
    const standard = oracle.year5000(c);
    if req.cacheHit || y.number != standard.number || y.openGateDay != standard.openGateDay ||
       y.closeGateDay != standard.closeGateDay || y.openGateIndex != standard.openGateIndex ||
       y.closeGateIndex != standard.closeGateIndex then halt("Не збігаються роки або стан кешу.");
    const s = sauce(c, standard.openGateDay + 1);
    for n in catalogs {
      const actual = discoverNames(req, n);
      const k = if n == 17 then chooseCutletCount(s, standard) else chooseMonthCount(s, standard);
      const seal = if n == 17 then 22 else 33;
      const stream = askBowl(s, 5, seal);
      const size = fallingFactorialBig(n, k);
      const pos = chooseRank(stream, size);
      const expected = if n == 17 then chooseCutletNameIndices(s, k) else chooseMonthNameIndices(s, k);
      if actual.k != k || actual.first != stream.first || actual.step != stream.directionStep ||
         actual.familySize != size || actual.chosenRank != pos then halt("Помилка вибору рангу назв.");
      if hasRepeatedName(expected, n, k) then halt("Повтор у нормативному еталоні.");
      if hasRepeatedName(actual.names, n, k) then repeatedRows += 1;
      if !sameNames(actual.names, expected) then differences += 1;
      writeln("NAME|", i, "|", n, "|", k, "|", actual.first, "|", actual.step,
              "|", actual.familySize, "|", actual.chosenRank);
      emitNames("OLD", actual.names);
      emitNames("REF", expected);
      checkPatch(patchedNames(req,n),actual.names,expected);
    }
  }
  if repeatedRows != 17 || differences != 18 then halt("Не підтверджено історичний дефект назв.");

  // Крайні ранги штучних родин окремо від календарних запитів.
  for n in catalogs {
    for probe in 1..4 {
      const k = if probe <= 2 then 1 else n;
      const pos = if probe % 2 == 1 then new bigint(1) else fallingFactorialBig(n, k);
      const actual = legacyNameRowWithRepeats(n, k, pos);
      const expected = unrankDistinctNameIndices(n, k, pos);
      if hasRepeatedName(expected, n, k) || hasRepeatedName(actual, n, k) != (k == n) then
        halt("Неправильний результат перевірки повторів на межі.");
      const equalRows = sameNames(actual, expected);
      if equalRows != (k == 1) then halt("Не підтверджено граничний контроль назв.");
      if equalRows then controls += 1;
      writeln("EDGE|", n, "|", k, "|", pos);
      emitNames("OLD", actual);
      emitNames("REF", expected);
      checkPatch(namesAt(n,k,pos),actual,expected);
    }
  }
  if controls != 4 then halt("Не підтверджено чотири граничні збіги.");
  testSmall();
  writeln("STAGE_45_PATCH22_GREEN");
}
