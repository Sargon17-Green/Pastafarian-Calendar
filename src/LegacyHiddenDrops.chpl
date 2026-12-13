module LegacyHiddenDrops {
  use BigInteger;
  use ExactMath only save, square;
  use LegacyStoneMutation only StoneState;

  record HiddenWorkCounts {
    var action: bigint;
    var target: bigint;
    var distance: bigint;
    var connection: bigint;
    var direction: int;
  }

  // На етапі 10 таблицю коефіцієнтів навмисно збережено у зворотному порядку.
  // Історична помилка полягає в тому, що індекс k не перераховується за віддаленістю.
  const LEGACY_HIDDEN_COEFF_REVERSED_A: [1..7] int = [15, 13, 11, 9, 7, 5, 3];
  const LEGACY_HIDDEN_COEFF_REVERSED_B: [1..7] int = [22, 19, 16, 13, 10, 7, 4];
  const LEGACY_HIDDEN_COEFF_REVERSED_C: [1..7] int = [30, 26, 22, 18, 14, 10, 6];
  const LEGACY_HIDDEN_COEFF_REVERSED_D: [1..7] int = [32, 28, 24, 20, 16, 12, 8];

  const HIDDEN_STONE_KIND: [1..7] int = [1, 2, 3, 4, 5, 1, 2];

  proc stoneValue(const ref state: StoneState, kind: int): bigint {
    select kind {
      when 1 do return state.wheat;
      when 2 do return state.barley;
      when 3 do return state.salt;
      when 4 do return state.bitter;
      when 5 do return state.red;
      otherwise do halt("Невідомий вид каменю для прихованої краплі.");
    }
    return new bigint(0);
  }

  proc hiddenStoneKind(grind: int): int {
    if grind < 1 || grind > 7 then
      halt("Індекс помелу прихованої краплі поза межами 1..7.");
    return HIDDEN_STONE_KIND[grind];
  }

  proc makeHiddenDropWrong(k: int,
                           const ref counts: HiddenWorkCounts,
                           const ref stones: [1..46] StoneState): bigint {
    if k < 1 || k > 7 then
      halt("Індекс прихованої краплі поза межами 1..7.");

    // Навмисно помилково: k=1 читає рядок коефіцієнтів для k=7.
    const a = LEGACY_HIDDEN_COEFF_REVERSED_A[k];
    const b = LEGACY_HIDDEN_COEFF_REVERSED_B[k];
    const c = LEGACY_HIDDEN_COEFF_REVERSED_C[k];
    const d = LEGACY_HIDDEN_COEFF_REVERSED_D[k];

    var x = counts.action
          + a * counts.target
          + b * counts.distance
          + c * counts.connection
          + d * counts.direction;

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

  // Значення також зберігаються від кінця до початку. Функція доступу зберігає
  // семантику k=1 як найближчої краплі. Це не виправляє дефект коефіцієнтів.
  proc buildHiddenDropsWithLegacyReversedCoefficients(
      const ref counts: HiddenWorkCounts,
      const ref stones: [1..46] StoneState): [1..7] bigint {
    var legacyHidden: [1..7] bigint;
    for k in 1..7 do
      legacyHidden[8-k] = makeHiddenDropWrong(k, counts, stones);
    return legacyHidden;
  }

  proc hiddenByNearness(const ref legacyHidden: [1..7] bigint,
                        k: int): bigint {
    if k < 1 || k > 7 then
      halt("Індекс доступу до прихованої краплі поза межами 1..7.");
    return legacyHidden[8-k];
  }
}
