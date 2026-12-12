module Patch26OpenClosedYear {
  use BigInteger;
  use Patch18YearWalk;
  use Discovery26ClosedOpening only AnchoredRoute;

  // Замкнений з обох боків історичний обхід неоднозначний на спільних
  // воротах. Його залишено для перевірки. Додатковий перехід на рівності
  // віддає ворота єдиному року, що завершується цього дня.
  proc walkOpenClosed(ref route: AnchoredRoute, const ref start: HistoricalYear,
                      const ref target: bigint): YearWalkResult {
    var y = start;
    var forward = new bigint(0), backward = new bigint(0);
    while target > y.closeGateDay {
      y = route.step(y, 1);
      forward += 1;
    }
    while target <= y.openGateDay {
      y = route.step(y, -1);
      backward += 1;
    }
    checkInterval(y);
    if target <= y.openGateDay || target > y.closeGateDay ||
       (forward != 0 && backward != 0) ||
       forward - backward != y.number - start.number then
      halt("Порушено межі або послідовність обходу.");
    return new YearWalkResult(y, oldJumpGuess(start, target), forward, backward);
  }
}
