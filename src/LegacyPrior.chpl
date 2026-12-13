module LegacyPrior {
  use BigInteger;

  // Стара процедура читає видимі краплі. Для недодатних індексів значення відсутнє.
  // Модуль навмисно не перетворює такі індекси на індекси прихованих крапель.
  record LegacyPriorResult {
    var hasValue: bool = false;
    var slot: int = 0;
    var value: bigint;
  }

  proc legacyPrior(const ref dropStore: [1..46] bigint,
                   i: int, back: int): LegacyPriorResult {
    const slot = i - back;
    var result: LegacyPriorResult;
    result.slot = slot;

    if slot < 1 || slot > 46 {
      result.hasValue = false;
      result.value = 0;
      return result;
    }

    result.hasValue = true;
    result.value = dropStore[i-back];
    return result;
  }
}
