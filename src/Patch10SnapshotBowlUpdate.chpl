module Patch10SnapshotBowlUpdate {
  use BigInteger;
  use ExactMath only save, square, wrap1;
  use LegacyStoneMutation only StoneState;

  proc legacySnapshotBowlUpdatePatched(i: int, const ref drop: bigint,
      const ref stone: StoneState, const ref order: [1..6] int,
      const ref pours: [1..6] bigint, ref bowls: [1..6] bigint) {
    const stoneByPos: [1..6] bigint =
      [stone.wheat, stone.barley, stone.salt, stone.bitter, stone.red, stone.wheat];

    const vaultOld = bowls;
    var pending = bowls;

    for pos in 1..6 {
      const id = order[pos];
      const prevId = order[wrap1(pos-1, 6)];
      const nextId = order[wrap1(pos+1, 6)];
      const s = vaultOld[id] + 2*vaultOld[prevId] + 3*vaultOld[nextId] +
                pours[pos] + drop + stoneByPos[pos];
      pending[id] = save(square(s) + 5*vaultOld[prevId]*vaultOld[nextId] + i*pos);
    }

    bowls = pending;
  }
}
