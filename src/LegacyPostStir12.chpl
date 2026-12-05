module LegacyPostStir12 {
  use BigInteger;
  use ExactMath only save, square, wrap1;
  use Patch08Adapter only patchedOrderFromDrop;

  record PostStir12Result {
    var bowls: [1..6] bigint;
    var finalOrder: [1..6] int;
    var savedSums: [1..12] bigint;
    var orderNumbers: [1..12] bigint;
    var orders: [1..12, 1..6] int;
  }

  // Discovery11 preserves the historical mutable-order behavior:
  // each post-stir replaces order, so the returned finalOrder is stir 12,
  // not the order used by visible drop 46. Patch11 will add the latch.
  proc legacyPostStir12(const ref initialBowls: [1..6] bigint): PostStir12Result {
    var result: PostStir12Result;
    result.bowls = initialBowls;

    for stir in 1..12 {
      const old = result.bowls;
      const savedBowlSum = save(old[1] + old[2] + old[3] +
                                old[4] + old[5] + old[6] + 149*stir);
      const orderResult = patchedOrderFromDrop(savedBowlSum);
      if !orderResult.hasOrder || orderResult.outOfRange then
        halt("PostStir12 could not unrank its bounded bowl order.");

      const orderNumber = orderResult.oneBasedOrderNumber;
      const order = orderResult.order;
      var pending = old;

      for position in 1..6 {
        const bowlId = order[position];
        const prevId = order[wrap1(position-1, 6)];
        const nextId = order[wrap1(position+1, 6)];
        const s = old[bowlId] + 3*old[prevId] + 5*old[nextId] +
                  savedBowlSum + stir + position*position;
        pending[bowlId] = save(square(s) + 7*old[prevId]*old[nextId]);
        result.orders[stir, position] = bowlId;
      }

      result.savedSums[stir] = savedBowlSum;
      result.orderNumbers[stir] = orderNumber;
      result.finalOrder = order;
      result.bowls = pending;
    }

    return result;
  }
}
