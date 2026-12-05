module LegacyBowlStir {
  use BigInteger;
  use ExactMath only save, square, wrap1;
  use LegacyStoneMutation only StoneState;

  proc legacyInPlaceBowlUpdateWrong(i: int, const ref drop: bigint,
      const ref stone: StoneState, const ref order: [1..6] int,
      const ref pours: [1..6] bigint, ref working: [1..6] bigint) {
    const stoneByPos: [1..6] bigint =
      [stone.wheat, stone.barley, stone.salt, stone.bitter, stone.red, stone.wheat];
    for pos in 1..6 {
      const id = order[pos];
      const prevId = order[wrap1(pos-1, 6)];
      const nextId = order[wrap1(pos+1, 6)];
      const s = working[id] + 2*working[prevId] + 3*working[nextId] +
                pours[pos] + drop + stoneByPos[pos];
      working[id] = save(square(s) + 5*working[prevId]*working[nextId] + i*pos);
    }
  }
}
