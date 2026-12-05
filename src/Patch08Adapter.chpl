module Patch08Adapter {
  use BigInteger;
  use ExactMath only regularMod;
  use LegacyPermutationOrder only oldPermutationUnrank0;

  record PatchedPermutationResult {
    var dropValue: bigint;
    var oneBasedOrderNumber: bigint;
    var legacyRank0: bigint;
    var hasOrder: bool = false;
    var outOfRange: bool = false;
    var order: [1..6] int;
  }

  proc patchedOrderFromDrop(const ref dropValue: bigint): PatchedPermutationResult {
    var result: PatchedPermutationResult;
    result.dropValue = dropValue;
    const oneBased = regularMod(dropValue - 1, 720) + 1;
    const legacyRank0 = oneBased - 1;
    const legacy = oldPermutationUnrank0(legacyRank0);
    result.oneBasedOrderNumber = oneBased;
    result.legacyRank0 = legacyRank0;
    result.hasOrder = legacy.hasOrder;
    result.outOfRange = legacy.outOfRange;
    result.order = legacy.order;
    return result;
  }
}
