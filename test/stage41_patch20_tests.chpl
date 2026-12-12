use BigInteger;
use ExactMath only FOUNDATION_DAY;
use Patch18YearWalk only HistoricalGateLedger;
use Patch19GuardedYearCache only GuardedYearNumberCache;
use Discovery20OriginalTarget;
use Patch20FirstDaySauce;
use NormativeOracle only GateOracle, sauce, askBowl, chooseCutletCount;

proc emitChoice(tag: string, const ref choice: StructureChoice) {
  write(tag, "|", choice.sauceDay);
  for b in choice.bowls do write("|", b);
  for id in choice.latch do write("|", id);
  writeln("|", choice.first, "|", choice.step, "|", choice.chosenRank, "|", choice.cutletCount);
}

proc main() {
  var gates: HistoricalGateLedger;
  var cache: GuardedYearNumberCache;
  var oracle: GateOracle;
  const c = FOUNDATION_DAY;
  const a = oracle.year5000(c);
  const b = oracle.nextYear(c, a);
  var different = 0;
  var wrong = 0;
  var controls = 0;
  const dates: [1..10] int = [-15057702, -15057701, -15055581, -15053460, -15053459,
                           -15053458, -15053457, -15050675, -15047893, -15047892];
  for i in 1..10 {
    const t = new bigint(dates[i]);
    const req = requestStructure(gates, cache, c, t);
    const y = req.payload.year;
    const standard = if i <= 5 then a else b;
    if y.number != standard.number || y.openGateDay != standard.openGateDay ||
       y.closeGateDay != standard.closeGateDay || y.openGateIndex != standard.openGateIndex ||
       y.closeGateIndex != standard.closeGateIndex || req.cacheHit != (i != 1 && i != 6) then
      halt("Не збігаються роки або стани кешу.");
    writeln("YEAR|",i,"|",c,"|",t,"|",y.number,"|",y.openGateIndex,"|",y.closeGateIndex,
            "|",y.openGateDay,"|",y.closeGateDay,"|",req.cacheHit:int);
    const actual = discoverStructure(req);
    emitChoice("OLD", actual);
    const firstDay = standard.openGateDay + 1;
    const s = sauce(c, firstDay);
    const stream = askBowl(s, 2, 20);
    const count = chooseCutletCount(s, standard);
    var expected: StructureChoice;
    expected.sauceDay = firstDay;
    expected.bowls = s.bowls;
    expected.latch = s.orderAtDrop46;
    expected.first = stream.first;
    expected.step = stream.directionStep;
    expected.chosenRank = count - 5;
    expected.cutletCount = count;
    emitChoice("REF", expected);
    const receipt = structureWithScar(req);
    const fixed = receipt.choice;
    write("GHOST|",receipt.ghostDay);
    for z in receipt.ghostBowls do write("|",z);
    for z in receipt.ghostLatch do write("|",z);
    writeln("|", receipt.ghostShort, "|", receipt.ghostWide);
    emitChoice("PATCH", fixed);
    writeln("TRACE|",i,"|",receipt.rebuilt:int,"|",receipt.authoritative.shortDispatches,
            "|",receipt.authoritative.wideDispatches);
    for j in 1..6 {
      if receipt.ghostBowls[j] != actual.bowls[j] || receipt.ghostLatch[j] != actual.latch[j] ||
         fixed.bowls[j] != s.bowls[j] || fixed.latch[j] != s.orderAtDrop46[j] then
        halt("Втрата стану одного з маршрутів.");
    }
    if receipt.ghostDay != t || receipt.rebuilt != (t != firstDay) || fixed.sauceDay != firstDay ||
       fixed.first != stream.first || fixed.step != stream.directionStep || fixed.cutletCount != count ||
       fixed.chosenRank != count - 5 || receipt.authoritative.shortDispatches != 1 ||
       receipt.authoritative.wideDispatches != 0 then halt("Помилка вибору на першому дні.");
    if actual.first != stream.first then different += 1;
    if actual.cutletCount != count then wrong += 1;
    if t == firstDay && actual.first == stream.first && actual.cutletCount == count then controls += 1;
  }
  if controls != 2 || different != 8 || wrong != 7 then halt("Не підтверджено точну причину розбіжності.");
  writeln("STAGE_41_PATCH20_GREEN");
}
