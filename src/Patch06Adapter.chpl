module Patch06Adapter {
  use BigInteger;
  use LegacyPrior only legacyPrior;
  use LegacyHiddenDrops only hiddenByNearness;

  record PatchedPriorResult {
    var hasValue: bool = false;
    var slot: int = 0;
    // 1 — пряме читання історії видимих крапель, 2 — перерахунок індексу для прихованих крапель.
    var sourceKind: int = 0;
    var hiddenIndex: int = 0;
    var value: bigint;
  }

  proc priorPatch(const ref dropStore: [1..46] bigint,
                  const ref hiddenStore: [1..7] bigint,
                  i: int, back: int): PatchedPriorResult {
    const slot = i - back;
    var result: PatchedPriorResult;
    result.slot = slot;

    if slot >= 1 {
      const raw = legacyPrior(dropStore, i, back);
      result.hasValue = raw.hasValue;
      result.value = raw.value;
      result.sourceKind = 1;
      return result;
    }

    const hiddenK = 1 - slot;
    result.sourceKind = 2;
    result.hiddenIndex = hiddenK;
    if hiddenK < 1 || hiddenK > 7 {
      result.hasValue = false;
      result.value = 0;
      return result;
    }

    result.value = hiddenByNearness(hiddenStore, hiddenK);
    result.hasValue = true;
    return result;
  }
}
