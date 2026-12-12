module Patch20FirstDaySauce {
  use BigInteger;
  use Discovery20OriginalTarget only StructureRequest, StructureChoice, oldStructureSauce, chooseStructureCount;
  use Discovery14LegacyWideSelector only Discovery14Context, makeDiscovery14Context;

  record StructureDetour {
    var ghostDay: bigint;
    var ghostBowls: [1..6] bigint;
    var ghostLatch: [1..6] int;
    var ghostShort: int;
    var ghostWide: int;
    var rebuilt: bool;
    var authoritative: Discovery14Context;
    var choice: StructureChoice;
  }

  // Історичний виклик з початковою датою залишається для діагностики.
  // Якщо дати рівні, передаємо вже обчислений стан після знімка.
  // Інакше повторюємо обчислення на першому дні року до єдиного вибору.
  proc structureWithScar(const ref req: StructureRequest): StructureDetour {
    const day = req.payload.year.openGateDay + 1;
    const c = req.payload.calculationDay;
    const ghost = oldStructureSauce(c, req.targetDay);
    var result: StructureDetour;
    result.ghostDay = req.targetDay;
    result.ghostBowls = ghost.prior.scar.prior.patch11FinalBowls;
    result.ghostLatch = ghost.prior.scar.prior.patch11OrderAt46Latch;
    result.rebuilt = req.targetDay != day;
    // Після передавання стану читати початковий контекст уже не можна.
    result.ghostShort = ghost.shortDispatches;
    result.ghostWide = ghost.wideDispatches;
    if result.ghostShort != 0 || result.ghostWide != 0 then halt("Старий контекст виконав вибір.");
    if result.rebuilt then result.authoritative = makeDiscovery14Context(c, day);
    else result.authoritative = ghost;
    result.choice = chooseStructureCount(req, result.authoritative, day);
    return result;
  }
}
