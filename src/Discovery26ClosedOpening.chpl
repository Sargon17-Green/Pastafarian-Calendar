module Discovery26ClosedOpening {
  use BigInteger;
  use Map;
  use Patch18YearWalk;

  // Зворотна навігація всередині вже побудованої послідовності читає сусіда.
  // Повторний вибір з іншою печаткою не є оберненою операцією.
  record AnchoredRoute {
    var gates: HistoricalGateLedger;
    var calculation: bigint;
    var known: map(string, HistoricalYear);

    proc ref beginRoute(const ref c: bigint): HistoricalYear {
      if known.size == 0 {
        calculation = c;
        const anchor = anchorYear5000Patched(gates, calculation);
        known.add("5000", anchor);
      }
      if c != calculation then halt("Змінено день розрахунку для маршруту.");
      return try! known["5000"];
    }

    proc ref step(const ref y: HistoricalYear, direction: int): HistoricalYear {
      if direction != 1 && direction != -1 then halt("Некоректний напрямок переходу.");
      const key = (y.number + direction):string;
      if !known.contains(key) {
        const fresh = if direction == 1 then patchedNextYear(gates, calculation, y)
                      else patchedPreviousYear(gates, calculation, y);
        known.add(key, fresh);
      }
      const neighbor = try! known[key];
      if neighbor.number != y.number + direction ||
         (direction == 1 && (neighbor.openGateIndex != y.closeGateIndex ||
                             neighbor.openGateDay != y.closeGateDay)) ||
         (direction == -1 && (neighbor.closeGateIndex != y.openGateIndex ||
                              neighbor.closeGateDay != y.openGateDay)) then
        halt("Маршрут не містить спільних воріт.");
      return neighbor;
    }
  }

  // Збережена історична гіпотеза. Рівність не спричиняє кроку назад.
  proc legacyClosedWalk(ref route: AnchoredRoute, const ref start: HistoricalYear,
                        const ref target: bigint): YearWalkResult {
    var y = start;
    var forward = new bigint(0), backward = new bigint(0);
    while target > y.closeGateDay {
      y = route.step(y, 1);
      forward += 1;
    }
    while target < y.openGateDay {
      y = route.step(y, -1);
      backward += 1;
    }
    return new YearWalkResult(y, oldJumpGuess(start, target), forward, backward);
  }
}
