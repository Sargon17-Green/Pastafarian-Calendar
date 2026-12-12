use BigInteger;
use List;
use Patch18YearWalk only HistoricalGateLedger;
use Patch19GuardedYearCache only GuardedYearNumberCache;
use Discovery20OriginalTarget only requestStructure;
use Discovery21AllPartitions only discoverPartition;
use NormativeOracle only GateOracle, sauce, askBowl, chooseCutletCount,
                         chooseCutletPartition, CutletPartitionCounter, chooseRank;

proc main() {
  var gates: HistoricalGateLedger;
  var cache: GuardedYearNumberCache;
  var oracle: GateOracle;
  var different = 0;
  var missing = 0;
  var controls = 0;
  const dates: [1..9] int = [-15055671, -15055326, -15056615, -15053677, -15057703,
                            -15052605, -15051795, -15055670, -15055672];
  for i in 1..9 {
    const c = new bigint(dates[i]);
    const req = requestStructure(gates, cache, c, c);
    const y = req.payload.year;
    const actual = discoverPartition(req);
    const standard = oracle.year5000(c);
    if req.cacheHit || y.number != standard.number || y.openGateDay != standard.openGateDay ||
       y.closeGateDay != standard.closeGateDay || y.openGateIndex != standard.openGateIndex ||
       y.closeGateIndex != standard.closeGateIndex then halt("Не збігаються роки або стан кешу.");

    const s = sauce(c, standard.openGateDay + 1);
    const k = chooseCutletCount(s, standard);
    const stream = askBowl(s, 2, 21);
    const expected = chooseCutletPartition(oracle, c, s, standard, k);
    const gaps = standard.closeGateIndex - standard.openGateIndex;
    // Додаткова перевірка старого маршруту на родині без обов'язкової межі.
    var allParts: CutletPartitionCounter;
    allParts.totalGaps = gaps;
    allParts.slotsTotal = k;
    allParts.requiredBoundary = -1;
    const sizeAll = allParts.countAll();
    const oldRank = chooseRank(stream, sizeAll);
    const unrestricted = allParts.unrank1(oldRank);
    if actual.cutletCount != k || actual.first != stream.first ||
       actual.step != stream.directionStep || actual.familySize != sizeAll ||
       actual.chosenRank != oldRank || actual.parts.size != k ||
       unrestricted.size != k || expected.size != k then halt("Помилка сімейства або вибору рангу.");

    var gateId = 0;
    const exact = oracle.exactGateIndex(c, gateId);
    const isInterior = exact && standard.openGateIndex < gateId && gateId < standard.closeGateIndex;
    var oldEnd = standard.openGateIndex;
    var refEnd = standard.openGateIndex;
    var oldHas = false;
    var refHas = false;
    var differs = false;
    for j in 0..<k {
      if actual.parts[j] != unrestricted[j] || actual.parts[j] < 1 || expected[j] < 1 then
        halt("Неправильна частина розбиття.");
      oldEnd += actual.parts[j];
      refEnd += expected[j];
      if oldEnd == gateId then oldHas = true;
      if refEnd == gateId then refHas = true;
      if actual.parts[j] != expected[j] then differs = true;
    }
    if oldEnd != standard.closeGateIndex || refEnd != standard.closeGateIndex ||
       (isInterior && !refHas) then halt("Порушено межі року або обов'язкову межу еталона.");
    const omitted = isInterior && !oldHas;
    if differs != (i == 1 || i == 2 || i == 3 || i == 6 || i == 7) ||
       omitted != (i == 2 || i == 3 || i == 7) then halt("Не підтверджено очікувану розбіжність.");
    if differs then different += 1;
    else controls += 1;
    if omitted then missing += 1;

    writeln("CASE|", i, "|", c, "|", y.openGateIndex, "|", y.closeGateIndex, "|",
            y.openGateDay, "|", y.closeGateDay, "|", k, "|", actual.first, "|", actual.step);
    write("OLD|", actual.familySize, "|", actual.chosenRank);
    for part in actual.parts do write("|", part);
    writeln();
    write("REF");
    for part in expected do write("|", part);
    writeln();
  }
  if different != 5 || missing != 3 || controls != 4 then halt("Недостатні докази дефекту.");
  writeln("STAGE_42_DISCOVERY21_EXPECTED_RED");
}
