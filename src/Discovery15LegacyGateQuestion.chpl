module Discovery15LegacyGateQuestion {
  use BigInteger;
  use ExactMath only FOUNDATION_DAY, absBig;
  use Discovery13BiasedSelector;
  use Discovery14LegacyWideSelector;
  use Patch14WideSelector;

  record Discovery15GateReceipt {
    var queried: bool = false;
    var questionDay: bigint;
    var first: bigint;
    var directionStep: int;
    var accepted: bigint;
    var rejected: bigint;
    var rank: bigint;
    var gap: bigint;
  }

  proc oldGateQuestionDay(const ref magnitude: bigint): bigint {
    if magnitude < 0 then halt("Величина кроку має бути невід’ємною");
    return FOUNDATION_DAY + magnitude;
  }

  // Історична помилка: обидва напрями запитують додатний бік.
  proc discovery15GateRequest(const ref signedGateStep: bigint): Discovery15GateReceipt {
    var receipt: Discovery15GateReceipt;
    if signedGateStep == 0 {
      receipt.questionDay = FOUNDATION_DAY;
      return receipt;
    }
    receipt.queried = true;
    receipt.questionDay = oldGateQuestionDay(absBig(signedGateStep));
    var ctx = makeDiscovery14Context(FOUNDATION_DAY, receipt.questionDay);
    const stream = discovery14Ask(ctx, 1, new bigint(1));
    const selected = patch14Pick(ctx, stream, new bigint(922));
    if ctx.shortDispatches != 1 || ctx.wideDispatches != 0 then
      halt("Некоректний маршрут проміжку воріт");
    receipt.first = stream.first;
    receipt.directionStep = stream.step;
    receipt.accepted = selected.accepted;
    receipt.rejected = selected.rejected;
    receipt.rank = selected.selected;
    receipt.gap = 41 + receipt.rank;
    return receipt;
  }
}
