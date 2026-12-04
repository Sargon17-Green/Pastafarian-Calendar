module LegacyStoneMutation {
  use BigInteger;
  use ExactMath only save, square;

  // Five mutable stone values in canonical order: wheat, barley, salt, bitter, red.
  record StoneState {
    var wheat: bigint;
    var barley: bigint;
    var salt: bigint;
    var bitter: bigint;
    var red: bigint;
  }

  // Stage 8 deliberately preserves the historical in-place dependency bug.
  // Every assignment consumes the state left by the preceding assignment.
  proc mutateStonesWrong(i: int, ref state: StoneState): StoneState {
    state.wheat = save(square(state.wheat) + 3 * state.barley + i);
    state.barley = save(square(state.barley) + 5 * state.salt + state.wheat);
    state.salt = save(square(state.salt) + 7 * state.bitter + state.barley);
    state.bitter = save(square(state.bitter) + 11 * state.red + state.salt);
    state.red = save(square(state.red) + 13 * state.wheat + state.bitter);
    return state;
  }

  // The real Stage 8 builder uses the legacy mutator for rows 2..46.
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
