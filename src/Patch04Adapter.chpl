module Patch04Adapter {
  use BigInteger;
  use ExactMath only save, square;
  use LegacyStoneMutation only StoneState, mutateStonesWrong;

  // Латка 04: знімок фіксується до виклику старого послідовного mutator.
  // Legacy mutator виконується на окремій копії; усі п'ять полів потім
  // перезаписуються виключно значеннями з початкового snapshot.
  proc stonePatch(i: int, const ref state: StoneState): StoneState {
    const oldSnapshot = state;
    var garbage = oldSnapshot;

    // Виклик збережено для внутрішньої сумісності та історичного сліду.
    garbage = mutateStonesWrong(i, garbage);

    garbage.wheat = save(square(oldSnapshot.wheat)
                         + 3 * oldSnapshot.barley + i);
    garbage.barley = save(square(oldSnapshot.barley)
                          + 5 * oldSnapshot.salt + oldSnapshot.wheat);
    garbage.salt = save(square(oldSnapshot.salt)
                        + 7 * oldSnapshot.bitter + oldSnapshot.barley);
    garbage.bitter = save(square(oldSnapshot.bitter)
                          + 11 * oldSnapshot.red + oldSnapshot.salt);
    garbage.red = save(square(oldSnapshot.red)
                       + 13 * oldSnapshot.wheat + oldSnapshot.bitter);

    return garbage;
  }

  // Новий builder створює окрему виправлену таблицю; Stage 8 builder не змінено.
  proc getStoneTableThroughPatch04Builder(): [1..46] StoneState {
    var table: [1..46] StoneState;
    var state = new StoneState(new bigint(17), new bigint(29), new bigint(43),
                               new bigint(71), new bigint(101));
    table[1] = state;

    for i in 2..46 {
      state = stonePatch(i, state);
      table[i] = state;
    }
    return table;
  }
}
