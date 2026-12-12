module Patch23VirtualLengths {
  use BigInteger;
  use List;
  use Discovery20OriginalTarget only StructureRequest;
  use Patch20FirstDaySauce only structureWithScar;
  use Discovery22RepeatedNames only chooseMonthAmount;
  use Discovery14LegacyWideSelector only discovery14Ask;
  use Patch14WideSelector only patch14Pick;

  // Зберігаємо уявлення про впорядкований список, але замість кожного
  // рядка зберігаємо лише кількість суфіксів для кожної пари довжина/сума.
  record VirtualLegacyList {
    var length: int;
    var k: int;
    var cells: domain(2) = {0..0,0..0};
    var ways: [cells] bigint;

    proc ref build(length: int, k: int) {
      if length < 252 || length > 5778 || k < 3 || k > 47 ||
         length < 4*k || length > 123*k then halt("Неприпустимий розмір родини місяців.");
      this.length = length;
      this.k = k;
      cells = {0..k,0..length};
      for cell in ways do cell = new bigint(0);
      ways[0,0] = new bigint(1);
      for m in 1..k {
        var window = new bigint(0);
        for s in (4*m)..min(length,123*m) {
          window += ways[m-1,s-4];
          if s >= 124 then window -= ways[m-1,s-124];
          ways[m,s] = window;
        }
      }
    }

    proc count(): bigint {
      return ways[k,length];
    }

    // Упорядковані блоки за черговою довжиною збігаються із гілками
    // старого перебору. Пропускаємо цілий блок лише для більшого рангу.
    proc itemAt1(const ref position: bigint): list(int) {
      if position < 1 || position > count() then halt("Позиція поза списком довжин.");
      var cursor = position;
      var rem = length;
      var result = new list(int);
      for m in 0..<k by -1 {
        var took = false;
        for x in max(4,rem-123*m)..min(123,rem-4*m) {
          const ref blockSize = ways[m,rem-x];
          if cursor > blockSize then cursor -= blockSize;
          else {
            result.pushBack(x);
            rem -= x;
            took = true;
            break;
          }
        }
        if !took then halt("Немає продовження префікса довжин.");
      }
      if rem != 0 || cursor != 1 then halt("Не вичерпано суму або ранг.");
      return result;
    }
  }

  record ChosenLengths {
    var chosenRank: bigint;
    var lengths: list(int);
  }

  proc chooseLengths(const ref req: StructureRequest): ChosenLengths {
    var state = structureWithScar(req);
    const y = req.payload.year;
    const length = (y.closeGateDay-y.openGateDay):int;
    const k = chooseMonthAmount(state,length);
    var family: VirtualLegacyList;
    family.build(length,k);
    const stream = discovery14Ask(state.authoritative, 3, new bigint(31));
    const pick = patch14Pick(state.authoritative, stream, family.count());
    const lengths = family.itemAt1(pick.selected);
    return new ChosenLengths(pick.selected,lengths);
  }
}
