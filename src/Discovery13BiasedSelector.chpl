module Discovery13BiasedSelector {
  use BigInteger;
  use ExactMath only M, save, regularMod;
  use Patch12LatchedSuccessor;

  record Discovery13Stream {
    var first: bigint;
    var step: int;
  }

  proc discovery13Ask(const ref patched: Patch12Context, bowlId: int, const ref seal: bigint): Discovery13Stream {
    if bowlId < 1 || bowlId > 6 then halt("Неприпустимий ідентифікатор чаші.");
    const ref bowls = patched.scar.prior.patch11FinalBowls;
    const nextId = patched.actualSuccessors[bowlId];
    const a = bowls[bowlId] + seal + 181;
    var result: Discovery13Stream;
    result.first = save(a*a + 179*bowls[nextId] + seal);
    const b = result.first + seal + 194;
    const directionNumber = save(b*b + 193*result.first + 197*bowls[6]);
    result.step = if regularMod(directionNumber, 2) == 1 then 1 else -1;
    return result;
  }

  // Історична помилка полягає в тому, що значення з надлишкового хвоста одразу перетворюються на ранги без відхилення.
  proc biasedLegacyPick(const ref x: bigint, const ref n: bigint): bigint {
    if x < 1 || x > M || n < 1 || n > M then halt("Некоректні вхідні дані короткого вибору. [Invalid small selector input]");
    return regularMod(x - 1, n) + 1;
  }

  proc discovery13Pick(const ref stream: Discovery13Stream, const ref n: bigint): bigint {
    if stream.step != -1 && stream.step != 1 then halt("Неприпустимий напрямок потоку відповідей.");
    return biasedLegacyPick(stream.first, n);
  }
}
