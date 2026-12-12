module Patch22DistinctNames {
  use BigInteger;
  use List;
  use ExactMath only fallingFactorialBig;
  use Discovery20OriginalTarget only StructureRequest;
  use Discovery22RepeatedNames only discoverNames, legacyNameRowWithRepeats;

  record NameDetour {
    var names: list(int);
    var usedOld: bool;
  }

  // Спочатку відновлюємо цифри у змінних основах у зворотному порядку.
  // Кожний індекс тепер обирає лише серед назв, яких ще не було.
  proc partialPermutation(n: int, k: int, const ref position: bigint): list(int) {
    if n < 1 || k < 1 || k > n || position < 1 || position > fallingFactorialBig(n,k) then
      halt("Некоректний ранг часткової перестановки.");
    var digits: [1..k] int;
    var q = position - 1;
    for j in 1..k by -1 {
      const radix = new bigint(n - j + 1);
      digits[j] = (q % radix):int;
      q = q / radix;
    }
    if q != 0 then halt("Надлишкові цифри перестановки.");
    var used: [1..n] bool;
    var answer = new list(int);
    for digit in digits {
      var left = digit;
      for id in 1..n {
        if used[id] then continue;
        if left > 0 {
          left -= 1;
        } else {
          used[id] = true;
          answer.pushBack(id);
          break;
        }
      }
    }
    if answer.size != k then halt("Не вистачає різних назв.");
    return answer;
  }

  // Старий генератор збережено. Навіть унікальний ряд може мати інший ранг.
  proc decideNames(n: int, k: int, const ref position: bigint, const ref bad: list(int)): NameDetour {
    const correct = partialPermutation(n, k, position);
    var equal = bad.size == k;
    if equal {
      for j in 0..<k do if bad[j] != correct[j] then equal = false;
    }
    if equal then return new NameDetour(bad, true);
    return new NameDetour(correct, false);
  }

  proc namesAt(n: int, k: int, const ref position: bigint): NameDetour {
    const bad = legacyNameRowWithRepeats(n, k, position);
    return decideNames(n, k, position, bad);
  }

  proc patchedNames(const ref req: StructureRequest, n: int): NameDetour {
    const old = discoverNames(req, n);
    return decideNames(n, old.k, old.chosenRank, old.names);
  }
}
