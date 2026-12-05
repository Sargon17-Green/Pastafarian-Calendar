module LegacyPrior {
  use BigInteger;

  // Raw visible-history helper. Nonpositive slots have no value.
  // This module deliberately contains no hidden-history translation.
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
