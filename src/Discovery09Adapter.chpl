module Discovery09Adapter {
  use BigInteger;
  use LegacyPermutationOrder only oldPermutationUnrank0;

  record Discovery09PermutationResult {
    var inputRank0: bigint;
    var reverseRank0: bigint;
    var hasOrder: bool = false;
    var outOfRange: bool = false;
    var order: [1..6] int;
  }

  // Discovery09 deliberately interprets the valid Stage17 rank from the end.
  // Stage19 PATCH09 is responsible for correcting this legacy behavior.
  proc legacyReverseLexicographicOrder(const ref rank0: bigint): Discovery09PermutationResult {
    var result: Discovery09PermutationResult;
    const lastRank: bigint = 719;
    result.inputRank0 = rank0;
    result.reverseRank0 = lastRank - rank0;
    const legacy = oldPermutationUnrank0(result.reverseRank0);
    result.hasOrder = legacy.hasOrder;
    result.outOfRange = legacy.outOfRange;
    result.order = legacy.order;
    return result;
  }
}
