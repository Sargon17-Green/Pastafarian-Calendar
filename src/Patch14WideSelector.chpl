module Patch14WideSelector {
  use BigInteger;
  use ExactMath only M, regularMod;
  use Discovery13BiasedSelector;
  use Discovery14LegacyWideSelector;
  use Patch13UnbiasedSelector;

  record Patch14Selection {
    var places: int;
    var space: bigint;
    var wide0: bigint;
    var limit: bigint;
    var accepted: bigint;
    var rejected: bigint;
    var selected: bigint;
  }

  // Точний еквівалент послідовних кроків по тому самому широкому циклу.
  // Усі відхилені значення утворюють єдиний хвіст (limit, space].
  proc acceptWideNumber(const ref wide0: bigint, step: int,
                        const ref n: bigint, const ref space: bigint): Patch14Selection {
    if n <= M || space < n || wide0 < 1 || wide0 > space ||
       (step != 1 && step != -1) then halt("Некоректний широкий вибір");
    var result: Patch14Selection;
    result.space = space;
    result.wide0 = wide0;
    result.limit = (space / n) * n;
    result.accepted = wide0;
    if wide0 > result.limit {
      if step == 1 then result.rejected = space - wide0 + 1;
      else result.rejected = wide0 - result.limit;
      result.accepted = 1 + regularMod(wide0 - 1 + step * result.rejected, space);
    }
    result.selected = 1 + regularMod(result.accepted - 1, n);
    return result;
  }

  proc wideDetour(const ref stream: Discovery13Stream,
                  const ref n: bigint): Patch14Selection {
    if n <= M || stream.first < 1 || stream.first > M ||
       (stream.step != 1 && stream.step != -1) then halt("Некоректний широкий потік");
    var space = M;
    var places = 1;
    while space < n {
      space *= M;
      places += 1;
    }
    var wide0 = new bigint(1);
    var weight = new bigint(1);
    for j in 0..<places {
      const digit = regularMod(stream.first - 1 + stream.step * j, M);
      wide0 += digit * weight;
      weight *= M;
    }
    var result = acceptWideNumber(wide0, stream.step, n, space);
    result.places = places;
    return result;
  }

  proc patch14Pick(ref ctx: Discovery14Context,
                   const ref stream: Discovery13Stream,
                   const ref n: bigint): Patch14Selection {
    if n < 1 then halt("Розмір вибору має бути додатним");
    if n <= M {
      const old = discovery14Pick(ctx, stream, n);
      var result: Patch14Selection;
      result.places = 1;
      result.space = M;
      result.wide0 = stream.first;
      result.limit = (M / n) * n;
      result.accepted = old.accepted;
      result.rejected = old.rejected;
      result.selected = old.selected;
      return result;
    }
    ctx.wideDispatches += 1;
    return wideDetour(stream, n);
  }
}
