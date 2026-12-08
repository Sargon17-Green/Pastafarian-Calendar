module Patch15SignedGateQuestion {
  use BigInteger;
  use Discovery15LegacyGateQuestion only Discovery15GateReceipt, oldGateQuestionDay;
  use ExactMath only FOUNDATION_DAY, absBig;
  use Discovery13BiasedSelector;
  use Discovery14LegacyWideSelector;
  use Patch14WideSelector;

  // Зберігаємо стару функцію; лише від’ємний крок змінює бік запиту.
  proc gateQuestionDayPatch(const ref signedGateStep: bigint): bigint {
    var q = oldGateQuestionDay(absBig(signedGateStep));
    if signedGateStep < 0 then q = FOUNDATION_DAY - absBig(signedGateStep);
    return q;
  }
  proc patch15GateRequest(const ref signedGateStep: bigint): Discovery15GateReceipt {
    var receipt: Discovery15GateReceipt;
    if signedGateStep == 0 {
      receipt.questionDay = FOUNDATION_DAY;
      return receipt;
    }
    receipt.queried = true;
    receipt.questionDay = gateQuestionDayPatch(signedGateStep);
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
