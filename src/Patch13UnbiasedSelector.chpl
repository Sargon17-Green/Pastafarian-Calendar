module Patch13UnbiasedSelector {
  use BigInteger;
  use ExactMath only M, save;
  use Discovery13BiasedSelector;

  record Patch13Selection {
    var accepted: bigint;
    var rejected: bigint;
    var selected: bigint;
  }

  proc patch13Pick(const ref stream: Discovery13Stream, const ref n: bigint): Patch13Selection {
    if n < 1 || n > M || stream.first < 1 || stream.first > M then halt("Некоректні вхідні дані короткого вибору. [Invalid small selector input]");
    if stream.step != -1 && stream.step != 1 then halt("Неприпустимий напрямок потоку відповідей.");
    const limit = (M / n) * n;
    var result: Patch13Selection;
    result.accepted = stream.first;
    result.rejected = new bigint(0);
    while result.accepted > limit {
      result.accepted = save(result.accepted + stream.step);
      result.rejected += 1;
    }
    result.selected = biasedLegacyPick(result.accepted, n);
    return result;
  }
}
