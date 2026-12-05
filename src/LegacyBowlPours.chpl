module LegacyBowlPours {
  use BigInteger;
  use ExactMath only save, square;
  use LegacyHiddenDrops only HiddenWorkCounts;
  use LegacyStoneMutation only StoneState;

  proc initialBowlsThroughOldFactory(const ref counts: HiddenWorkCounts): [1..6] bigint {
    const primes: [1..6] int = [17, 19, 23, 29, 31, 37];
    var bowls: [1..6] bigint;
    for id in 1..6 {
      const seed = counts.action + counts.target * id + counts.distance
                 + counts.connection + counts.direction + primes[id] * primes[id];
      bowls[id] = save(square(seed) + id);
    }
    return bowls;
  }

  record FixedBowlReader {
    proc bowlByLegacyPosition(const ref oldBowls: [1..6] bigint, position: int): bigint {
      return oldBowls[position];
    }
  }

  // Історичний розрахунок завжди запитує позиції 1, 2, 3.
  proc legacyPours(i: int, const ref drop: bigint, const ref stone: StoneState,
                   const ref oldBowls: [1..6] bigint, const ref reader): [1..6] bigint {
    const dropSquared = square(drop);
    var pours: [1..6] bigint;
    pours[1] = save(dropSquared + stone.wheat  * reader.bowlByLegacyPosition(oldBowls, 1) + 3 * i);
    pours[2] = save(dropSquared + stone.barley * reader.bowlByLegacyPosition(oldBowls, 2) + 5 * i);
    pours[3] = save(dropSquared + stone.salt   * reader.bowlByLegacyPosition(oldBowls, 3) + 7 * i);
    return pours;
  }
}
