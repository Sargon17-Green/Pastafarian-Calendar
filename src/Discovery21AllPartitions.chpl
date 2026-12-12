module Discovery21AllPartitions {
  use List;
  use BigInteger;
  use Discovery20OriginalTarget only StructureRequest;
  use Patch20FirstDaySauce only structureWithScar;
  use Discovery14LegacyWideSelector only discovery14Ask;
  use Patch14WideSelector only patch14Pick;

  record PartitionReceipt {
    var cutletCount: int;
    var first: bigint;
    var step: int;
    var familySize: bigint;
    var chosenRank: bigint;
    var parts: list(int);
  }

  // k додатних частин задаються k−1 розрізами у n−1 проміжках.
  // Історичне припущення — можна вибирати серед усіх таких розрізів.
  proc combinationsExact(n: int, k: int): bigint {
    if k < 0 || k > n then return new bigint(0);
    var total = new bigint(1);
    for j in 1..min(k, n-k) do total = (total * (n - j + 1)) / j;
    return total;
  }

  proc allCompositionAt(gaps: int, slots: int, const ref position: bigint): list(int) {
    if slots < 1 || position < 1 || position > combinationsExact(gaps-1, slots-1) then
      halt("Хибний ранг розбиття.");
    var parts = new list(int);
    var remaining = gaps;
    var cursor = position;
    for left in 1..<slots by -1 {
      var value = 1;
      while value <= remaining - left {
        const size = combinationsExact(remaining-value-1, left-1);
        if cursor <= size then break;
        cursor -= size;
        value += 1;
      }
      if value > remaining-left then halt("Вичерпано родину розбиттів.");
      parts.pushBack(value);
      remaining -= value;
    }
    if remaining < 1 || cursor != 1 then halt("Некоректний залишок розбиття.");
    parts.pushBack(remaining);
    return parts;
  }

  proc discoverPartition(const ref req: StructureRequest): PartitionReceipt {
    var state = structureWithScar(req);
    const gaps = req.payload.year.closeGateIndex - req.payload.year.openGateIndex;
    const k = state.choice.cutletCount;
    const size = combinationsExact(gaps-1, k-1);
    const stream = discovery14Ask(state.authoritative, 2, new bigint(21));
    const pick = patch14Pick(state.authoritative, stream, size);
    const parts = allCompositionAt(gaps, k, pick.selected);
    return new PartitionReceipt(k, stream.first, stream.step, size, pick.selected, parts);
  }
}
