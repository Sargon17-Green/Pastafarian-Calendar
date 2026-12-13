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

  // Кожне пізнє перемішування замінює поточний порядок. Поле finalOrder містить порядок після кроку 12.
  // У латці 11 викликач окремо зберігає зафіксований порядок краплі 46 поза цим результатом.
  proc legacyPostStir12(const ref initialBowls: [1..6] bigint): PostStir12Result {
    var result: PostStir12Result;
    result.bowls = initialBowls;

    for stir in 1..12 {
      const old = result.bowls;
      const savedBowlSum = save(old[1] + old[2] + old[3] +
                                old[4] + old[5] + old[6] + 149*stir);
      const orderResult = patchedOrderFromDrop(savedBowlSum);
      if !orderResult.hasOrder || orderResult.outOfRange then
        halt("Під час пізніх перемішувань не вдалося відновити порядок чаш за рангом у допустимих межах.");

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
