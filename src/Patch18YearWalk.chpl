module Patch18YearWalk {
  use BigInteger;
  use Map;
  use List;
  use ExactMath only FOUNDATION_DAY, floorDiv;
  use Patch15SignedGateQuestion only patch15GateRequest;
  use Discovery16LegacyYearMaximum only Discovery16YearCandidate, LEGACY_YEAR_MIN_DAYS;
  use Patch16YearMaximum only REAL_YEAR_MAX_PATCH;
  use Discovery17LegacyAnchorTie only askDiscovery17;
  use Patch17AnchorTie only makePatch17Context, dispatchPatch17;
  use Discovery14LegacyWideSelector only makeDiscovery14Context, discovery14Ask;
  use Patch14WideSelector only patch14Pick;

  record HistoricalYear {
    var number: bigint;
    var openGateIndex: int;
    var closeGateIndex: int;
    var openGateDay: bigint;
    var closeGateDay: bigint;
  }

  // Реєстр володіє лише воротами; жодного кешу років майбутнього етапу.
  record HistoricalGateLedger {
    var days: map(int, bigint);
    var low: int = 0;
    var high: int = 0;
    var ready: bool = false;

    proc ref beginLedger() {
      if !ready {
        days.add(0, FOUNDATION_DAY);
        ready = true;
      }
    }

    proc ref extend(direction: int) {
      beginLedger();
      if direction != 1 && direction != -1 then halt("Неприпустимий напрямок воріт.");
      const edge = if direction == 1 then high else low;
      const gateIndex = edge + direction;
      const receipt = patch15GateRequest(new bigint(gateIndex));
      if !receipt.queried || receipt.gap < 42 || receipt.gap > 963 then
        halt("Неприпустимий проміжок історичного маршруту.");
      const day = days.get(edge, new bigint(0)) + direction * receipt.gap;
      days.add(gateIndex, day);
      if direction == 1 then high = gateIndex;
      else low = gateIndex;
    }

    proc ref at(gateIndex: int): bigint {
      beginLedger();
      while gateIndex < low do extend(-1);
      while gateIndex > high do extend(1);
      if !days.contains(gateIndex) then halt("Відсутні обчислені ворота.");
      return days.get(gateIndex, new bigint(0));
    }

    proc ref cover(const ref left: bigint, const ref right: bigint) {
      beginLedger();
      while days.get(low, new bigint(0)) > left do extend(-1);
      while days.get(high, new bigint(0)) < right do extend(1);
    }
  }

  record YearWalkResult {
    var year: HistoricalYear;
    var jumpGuess: bigint;
    var nextCalls: bigint;
    var previousCalls: bigint;
  }

  // Незмінне старе припущення, тепер лише телеметрія.
  proc oldJumpGuess(const ref anchor: HistoricalYear, const ref targetDay: bigint): bigint {
    return anchor.number + floorDiv(targetDay - (anchor.openGateDay + 1), new bigint(365));
  }

  proc checkInterval(const ref y: HistoricalYear) {
    const length = y.closeGateDay - y.openGateDay;
    if y.closeGateIndex - y.openGateIndex < 6 ||
       length < LEGACY_YEAR_MIN_DAYS || length > REAL_YEAR_MAX_PATCH then
      halt("PATCH18: неприпустимий інтервал року.");
  }

  proc anchorYear5000Patched(ref gates: HistoricalGateLedger,
                             const ref calculationDay: bigint): HistoricalYear {
    gates.cover(calculationDay - REAL_YEAR_MAX_PATCH, calculationDay + REAL_YEAR_MAX_PATCH);
    var opening = new list(int);
    var closing = new list(int);
    for k in gates.low..gates.high {
      if gates.at(k) < calculationDay then opening.pushBack(k);
      else closing.pushBack(k);
    }
    // Розділяємо ворота за боками дня дії; фільтрування і порядок належать PATCH17.
    var raw = new list(Discovery16YearCandidate);
    for a in opening {
      const left = gates.at(a);
      for b in closing {
        const right = gates.at(b);
        raw.pushBack(new Discovery16YearCandidate(a, b, left, right));
      }
    }
    var ctx = makePatch17Context(calculationDay);
    const stream = askDiscovery17(ctx.prior);
    const pick = dispatchPatch17(ctx, stream, raw).selected;
    const y = new HistoricalYear(new bigint(5000), pick.openIndex, pick.closeIndex,
                                pick.openDay, pick.closeDay);
    checkInterval(y);
    if !(y.openGateDay < calculationDay && calculationDay <= y.closeGateDay) then
      halt("PATCH18: неправильний якір року 5000.");
    return y;
  }

  // Єдиний менеджер родини суміжного року: порядок визначається відстанню
  // в кількості воріт, а вибір проходить через історичний PATCH14.
  proc adjacentYear(ref gates: HistoricalGateLedger, const ref calculationDay: bigint,
                    const ref prior: HistoricalYear, direction: int): HistoricalYear {
    if direction != 1 && direction != -1 then halt("Неприпустимий напрямок року.");
    const sharedGateIndex = if direction == 1 then prior.closeGateIndex else prior.openGateIndex;
    const sharedDay = gates.at(sharedGateIndex);
    if sharedDay != (if direction == 1 then prior.closeGateDay else prior.openGateDay) then
      halt("Спільні ворота не збігаються.");
    var family = new list(int);
    var distance = 1;
    while true {
      const gateIndex = sharedGateIndex + direction * distance;
      const span = direction * (gates.at(gateIndex) - sharedDay);
      if span > REAL_YEAR_MAX_PATCH then break;
      if distance >= 6 && span >= LEGACY_YEAR_MIN_DAYS then family.pushBack(gateIndex);
      distance += 1;
    }
    if family.size == 0 then halt("Порожня родина суміжного року.");
    var ctx = makeDiscovery14Context(calculationDay, sharedDay);
    const seal = if direction == 1 then 11 else 12;
    const stream = discovery14Ask(ctx, 1, new bigint(seal));
    const rank = patch14Pick(ctx, stream, new bigint(family.size)).selected;
    if rank < 1 || rank > family.size then halt("Ранг суміжного року поза родиною.");
    const other = family[rank:int - 1];
    const otherDay = gates.at(other);
    const y = if direction == 1
      then new HistoricalYear(prior.number + 1, sharedGateIndex, other, sharedDay, otherDay)
      else new HistoricalYear(prior.number - 1, other, sharedGateIndex, otherDay, sharedDay);
    checkInterval(y);
    return y;
  }

  proc patchedNextYear(ref gates: HistoricalGateLedger, const ref calculationDay: bigint,
                       const ref prior: HistoricalYear): HistoricalYear {
    const y = adjacentYear(gates, calculationDay, prior, 1);
    if y.number != prior.number + 1 ||
       y.openGateIndex != prior.closeGateIndex ||
       y.openGateDay != prior.closeGateDay then
      halt("PATCH18: наступний рік не суміжний.");
    return y;
  }

  proc patchedPreviousYear(ref gates: HistoricalGateLedger, const ref calculationDay: bigint,
                           const ref prior: HistoricalYear): HistoricalYear {
    const y = adjacentYear(gates, calculationDay, prior, -1);
    if y.number != prior.number - 1 ||
       y.closeGateIndex != prior.openGateIndex ||
       y.closeGateDay != prior.openGateDay then
      halt("PATCH18: попередній рік не суміжний.");
    return y;
  }

  proc findYearByWalkPatch(ref gates: HistoricalGateLedger, const ref calculationDay: bigint,
                           const ref targetDay: bigint): YearWalkResult {
    const anchor = anchorYear5000Patched(gates, calculationDay);
    var y = anchor;
    var forward = new bigint(0);
    var backward = new bigint(0);
    while targetDay > y.closeGateDay {
      y = patchedNextYear(gates, calculationDay, y);
      forward += 1;
    }
    while targetDay <= y.openGateDay {
      y = patchedPreviousYear(gates, calculationDay, y);
      backward += 1;
    }
    if !(y.openGateDay < targetDay && targetDay <= y.closeGateDay) then
      halt("PATCH18: ціль поза знайденим роком.");
    if forward != 0 && backward != 0 then
      halt("PATCH18: змішано напрямки послідовного обходу.");
    // Телеметрія обчислюється після завершення авторитетного пошуку.
    return new YearWalkResult(y, oldJumpGuess(anchor, targetDay), forward, backward);
  }
}
