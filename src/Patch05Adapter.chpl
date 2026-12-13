module Patch05Adapter {
  use BigInteger;
  use ExactMath only save, square;
  use LegacyStoneMutation only StoneState;
  use LegacyHiddenDrops;

  record HiddenCoefficients {
    var a: int;
    var b: int;
    var c: int;
    var d: int;
  }

  proc coeffForHidden(k: int): HiddenCoefficients {
    if k < 1 || k > 7 then
      halt("Індекс коефіцієнта прихованої краплі поза межами 1..7.");

    // Значення k=1 позначає найближчу краплю. Перший рядок старої таблиці відповідає k=7.
    const legacyIndex = 8-k;
    var coefficients: HiddenCoefficients;
    coefficients.a = LEGACY_HIDDEN_COEFF_REVERSED_A[legacyIndex];
    coefficients.b = LEGACY_HIDDEN_COEFF_REVERSED_B[legacyIndex];
    coefficients.c = LEGACY_HIDDEN_COEFF_REVERSED_C[legacyIndex];
    coefficients.d = LEGACY_HIDDEN_COEFF_REVERSED_D[legacyIndex];
    return coefficients;
  }

  proc makeHiddenPatched(k: int,
                         const ref counts: HiddenWorkCounts,
                         const ref stones: [1..46] StoneState): bigint {
    if k < 1 || k > 7 then
      halt("Індекс виправленої прихованої краплі поза межами 1..7.");

    const coefficients = coeffForHidden(k);
    var x = counts.action
          + coefficients.a * counts.target
          + coefficients.b * counts.distance
          + coefficients.c * counts.connection
          + coefficients.d * counts.direction;

    // Нормативна контрольна сума п’яти каменів із рядка k.
    for kind in 1..5 do
      x += stoneValue(stones[k], kind);

    x = save(x);

    for grind in 1..7 {
      const beforeSquare = x;
      x = save(square(beforeSquare) + 3 * beforeSquare
               + stoneValue(stones[k], hiddenStoneKind(grind)) + grind);
    }

    return x;
  }

  proc buildHiddenWithBackwardStorage(
      const ref counts: HiddenWorkCounts,
      const ref stones: [1..46] StoneState): [1..7] bigint {
    var patchedHidden: [1..7] bigint;
    for k in 1..7 do
      patchedHidden[8-k] = makeHiddenPatched(k, counts, stones);
    return patchedHidden;
  }
}
