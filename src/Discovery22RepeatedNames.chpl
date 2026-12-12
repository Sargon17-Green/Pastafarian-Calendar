module Discovery22RepeatedNames {
  use BigInteger;
  use List;
  use ExactMath only fallingFactorialBig, regularMod, floorDiv;
  use Discovery20OriginalTarget only StructureRequest;
  use Patch20FirstDaySauce only StructureDetour, structureWithScar;
  use Discovery14LegacyWideSelector only discovery14Ask;
  use Patch14WideSelector only patch14Pick;

  record NameReceipt {
    var k: int;
    var first: bigint;
    var step: int;
    var familySize: bigint;
    var chosenRank: bigint;
    var names: list(int);
  }

  // Історична помилка — кожна цифра знову індексує весь каталог.
  proc legacyNameRowWithRepeats(n: int, k: int, const ref position: bigint): list(int) {
    if n < 1 || k < 1 || k > n || position < 1 || position > fallingFactorialBig(n,k) then
      halt("Ранг набору назв поза родиною.");
    var q = position - 1;
    var names = new list(int);
    for j in 1..k {
      names.pushBack(1 + regularMod(q, n):int);
      q = floorDiv(q, new bigint(n));
    }
    return names;
  }

  proc chooseMonthAmount(ref state: StructureDetour, length: int): int {
    if length < 252 || length > 5778 then halt("Довжина року поза межами.");
    const lo = (length+122)/123;
    const hi = min(47, length/4);
    const stream = discovery14Ask(state.authoritative, 3, new bigint(30));
    return lo - 1 + patch14Pick(state.authoritative, stream, new bigint(hi-lo+1)).selected:int;
  }

  proc discoverNames(const ref req: StructureRequest, n: int): NameReceipt {
    if n != 17 && n != 47 then halt("Невідомий каталог.");
    var state = structureWithScar(req);
    const y = req.payload.year;
    const k = if n == 17 then state.choice.cutletCount
              else chooseMonthAmount(state, (y.closeGateDay-y.openGateDay):int);
    const seal = if n == 17 then 22 else 33;
    const stream = discovery14Ask(state.authoritative, 5, new bigint(seal));
    const size = fallingFactorialBig(n, k);
    const pick = patch14Pick(state.authoritative, stream, size);
    const names = legacyNameRowWithRepeats(n, k, pick.selected);
    return new NameReceipt(k, stream.first, stream.step, size, pick.selected, names);
  }
}
