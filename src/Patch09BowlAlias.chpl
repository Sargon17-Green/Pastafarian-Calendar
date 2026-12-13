module Patch09BowlAlias {
  use BigInteger;
  use ExactMath only save, square;
  use LegacyStoneMutation only StoneState;

  // PATCH09 зіставляє кожній старій позиції канонічний ідентифікатор чаші на цій позиції.
  proc installOrderAliases(const ref order: [1..6] int): [1..6] int {
    var bowlAlias: [1..6] int;
    for position in 1..6 do
      bowlAlias[position] = order[position];
    return bowlAlias;
  }

  // Під час виправленого наливання всі звернення за старими позиціями проходять через цю таблицю відповідності.
  proc bowlByLegacyPosition(const ref oldBowls: [1..6] bigint,
                            const ref bowlAlias: [1..6] int,
                            position: int): bigint {
    return oldBowls[bowlAlias[position]];
  }

  proc patchedPours(i: int, const ref drop: bigint,
                    const ref stone: StoneState,
                    const ref oldBowls: [1..6] bigint,
                    const ref bowlAlias: [1..6] int): [1..6] bigint {
    const dropSquared = square(drop);
    var pours: [1..6] bigint;
    pours[1] = save(dropSquared + stone.wheat  * bowlByLegacyPosition(oldBowls, bowlAlias, 1) + 3 * i);
    pours[2] = save(dropSquared + stone.barley * bowlByLegacyPosition(oldBowls, bowlAlias, 2) + 5 * i);
    pours[3] = save(dropSquared + stone.salt   * bowlByLegacyPosition(oldBowls, bowlAlias, 3) + 7 * i);
    return pours;
  }
}
