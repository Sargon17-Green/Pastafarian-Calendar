module LegacyStoneMutation {
  use BigInteger;
  use ExactMath only save, square;

  // П’ять змінних значень каменів у канонічному порядку — пшениця, ячмінь, сіль, гіркота, червоне.
  record StoneState {
    var wheat: bigint;
    var barley: bigint;
    var salt: bigint;
    var bitter: bigint;
    var red: bigint;
  }

  // На етапі 8 навмисно збережено історичну помилку оновлення значень на місці.
  // Кожне присвоєння використовує стан після попереднього присвоєння.
  proc mutateStonesWrong(i: int, ref state: StoneState): StoneState {
    state.wheat = save(square(state.wheat) + 3 * state.barley + i);
    state.barley = save(square(state.barley) + 5 * state.salt + state.wheat);
    state.salt = save(square(state.salt) + 7 * state.bitter + state.barley);
    state.bitter = save(square(state.bitter) + 11 * state.red + state.salt);
    state.red = save(square(state.red) + 13 * state.wheat + state.bitter);
    return state;
  }

  // На етапі 8 під час побудови рядків 2..46 таблиці викликається старий алгоритм зміни каменів.
  proc getStoneTableThroughLegacyBuilder(): [1..46] StoneState {
    var table: [1..46] StoneState;
    var state = new StoneState(new bigint(17), new bigint(29), new bigint(43),
                               new bigint(71), new bigint(101));
    table[1] = state;

    for i in 2..46 {
      state = mutateStonesWrong(i, state);
      table[i] = state;
    }
    return table;
  }
}
