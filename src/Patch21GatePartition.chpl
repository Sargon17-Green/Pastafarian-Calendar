module Patch21GatePartition {
  use BigInteger;
  use List;
  use Patch18YearWalk only HistoricalGateLedger;
  use Discovery20OriginalTarget only StructureRequest;
  use Patch20FirstDaySauce only structureWithScar;
  use Discovery21AllPartitions only PartitionReceipt, combinationsExact, allCompositionAt;
  use Discovery14LegacyWideSelector only discovery14Ask;
  use Patch14WideSelector only patch14Pick;

  proc interiorOffset(ref gates: HistoricalGateLedger, const ref req: StructureRequest): int {
    const y = req.payload.year;
    const c = req.payload.calculationDay;
    if c <= y.openGateDay || c >= y.closeGateDay then return -1;
    for j in (y.openGateIndex+1)..<y.closeGateIndex {
      const d = gates.at(j);
      if d == c then return j - y.openGateIndex;
      if d > c then break;
    }
    return -1;
  }

  // Старий вибір з усіх розбиттів залишається застосовним без внутрішніх воріт.
  // Якщо один із розрізів обов’язковий, обираємо решту k−2 серед n−2 позицій.
  proc legalSize(gaps: int, slots: int, offset: int): bigint {
    if gaps < 1 || slots < 1 || slots > gaps then return new bigint(0);
    if offset == -1 then return combinationsExact(gaps-1, slots-1);
    if offset <= 0 || offset >= gaps then return new bigint(0);
    return combinationsExact(gaps-2, slots-2);
  }

  proc legalAt(gaps: int, slots: int, offset: int, const ref position: bigint): list(int) {
    if position < 1 || position > legalSize(gaps, slots, offset) then
      halt("Ранг за межами дозволених розбиттів.");
    if offset == -1 then return allCompositionAt(gaps, slots, position);
    var parts = new list(int);
    var cursor = position;
    var previous = 0;
    var needed = true;
    // Кожен блок є префіксом незміненої лексикографічної родини.
    // До розрізу відкидаємо лише блоки, що вже не можуть його містити.
    for left in 1..<slots by -1 {
      var found = false;
      for cut in (previous+1)..(gaps-left) {
        if needed && cut > offset then break;
        const pending = if needed && cut < offset then offset-cut else -1;
        const size = legalSize(gaps-cut, left, pending);
        if cursor > size {
          cursor -= size;
        } else {
          parts.pushBack(cut-previous);
          previous = cut;
          needed = pending != -1;
          found = true;
          break;
        }
      }
      if !found then halt("Вичерпано блоки префікса.");
    }
    if needed || cursor != 1 || previous >= gaps then halt("Порушено обов’язкову межу.");
    parts.pushBack(gaps-previous);
    return parts;
  }

  proc patchedPartition(ref gates: HistoricalGateLedger, const ref req: StructureRequest): PartitionReceipt {
    var state = structureWithScar(req);
    const gaps = req.payload.year.closeGateIndex - req.payload.year.openGateIndex;
    const k = state.choice.cutletCount;
    const offset = interiorOffset(gates, req);
    const size = legalSize(gaps, k, offset);
    const stream = discovery14Ask(state.authoritative, 2, new bigint(21));
    const pick = patch14Pick(state.authoritative, stream, size);
    const parts = legalAt(gaps, k, offset, pick.selected);
    return new PartitionReceipt(k, stream.first, stream.step, size, pick.selected, parts);
  }
}
