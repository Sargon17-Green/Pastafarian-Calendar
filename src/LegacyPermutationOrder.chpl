module LegacyPermutationOrder {
  use BigInteger;

  record LegacyPermutationResult {
    var rank0: bigint;
    var hasOrder: bool = false;
    var outOfRange: bool = false;
    var order: [1..6] int;
  }

  proc factorialInt(n: int): int {
    var value = 1;
    if n >= 2 {
      for i in 2..n do value *= i;
    }
    return value;
  }

  // Стара процедура відновлює перестановку за рангом від 0 до 719 включно.
  // Функція виклику нижче навмисно зберігає початковий ранг dropValue - 1
  // без нормалізації за модулем, яку запроваджує латка 08.
  proc oldPermutationUnrank0(const ref rank0: bigint): LegacyPermutationResult {
    var result: LegacyPermutationResult;
    result.rank0 = rank0;
    if rank0 < 0 || rank0 > 719 {
      result.outOfRange = true;
      return result;
    }

    var remaining: [1..6] int = [1, 2, 3, 4, 5, 6];
    var workingRank = rank0:int;
    for position in 1..6 {
      const slotsLeft = 7 - position;
      const block = factorialInt(slotsLeft - 1);
      const q = workingRank / block;
      workingRank = workingRank % block;
      result.order[position] = remaining[q + 1];
      if q + 1 < slotsLeft {
        for shiftPos in (q + 1)..(slotsLeft - 1) do
          remaining[shiftPos] = remaining[shiftPos + 1];
      }
    }

    result.hasOrder = true;
    return result;
  }

  proc legacyOrderFromDrop(const ref dropValue: bigint): LegacyPermutationResult {
    return oldPermutationUnrank0(dropValue - 1);
  }
}
