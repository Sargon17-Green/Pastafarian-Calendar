module LegacyDistance {
  use BigInteger;

  // Етап 6: історична відстань вимірюється між тегами, а не між днями.
  // Не виправляти тут; Patch 03 відповідає за нормативну хронологію.
  proc oldDistance(const ref calculationTag: bigint,
                   const ref targetTag: bigint): bigint {
    const delta = calculationTag - targetTag;
    if delta < 0 then return -delta;
    return delta;
  }
}
