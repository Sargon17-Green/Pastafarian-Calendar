module Discovery23MaterializedLengths {
  use BigInteger;
  use List;
  use Discovery20OriginalTarget only StructureRequest;
  use Patch20FirstDaySauce only structureWithScar;
  use Discovery14LegacyWideSelector only discovery14Ask;
  use Discovery21AllPartitions only combinationsExact;
  use Discovery22RepeatedNames only chooseMonthAmount;

  record LengthQuestion {
    var length: int;
    var k: int;
    var first: bigint;
    var step: int;
  }

  proc lengthQuestion(const ref req: StructureRequest): LengthQuestion {
    var state = structureWithScar(req);
    const length = (req.payload.year.closeGateDay-req.payload.year.openGateDay):int;
    const k = chooseMonthAmount(state, length);
    const stream = discovery14Ask(state.authoritative, 3, new bigint(31));
    return new LengthQuestion(length, k, stream.first, stream.step);
  }

  record LegacyLengthList {
    var exactCount: bigint;
    var rows: list(list(int));
    var truncated: bool;
  }

  // Лише діагностика розміру через включення та виключення.
  // Після віднімання чотирьох кожна змінна має верхню межу 119.
  proc measureFamily(length: int, k: int): bigint {
    if length < 252 || length > 5778 || k < 3 || k > 47 ||
       length < 4*k || length > 123*k then halt("Неприпустимі параметри року.");
    const rem = length - 4*k;
    var size = new bigint(0);
    for j in 0..(rem/120) {
      const term = combinationsExact(k,j)*combinationsExact(rem-120*j+k-1,k-1);
      if j%2 == 0 then size += term;
      else size -= term;
    }
    return size;
  }

  private proc appendLengths(ref dest: LegacyLengthList, ref current: list(int),
                             rem: int, left: int): void {
    if dest.rows.size >= 64 then return;
    if left == 0 {
      if rem != 0 then halt("Некоректний залишок довжин.");
      dest.rows.pushBack(current);
      return;
    }
    const lo = max(4, rem-123*(left-1));
    const hi = min(123, rem-4*(left-1));
    for value in lo..hi {
      current.pushBack(value);
      appendLengths(dest, current, rem-value, left-1);
      current.popBack();
      if dest.rows.size >= 64 then break;
    }
  }

  // Історичний список справді зберігає кожний рядок. Захисне обмеження
  // залишає видимий незавершений результат і не видає його за повну родину.
  proc materializeLengths(length: int, k: int): LegacyLengthList {
    var result: LegacyLengthList;
    result.exactCount = measureFamily(length,k);
    var current = new list(int);
    appendLengths(result,current,length,k);
    result.truncated = result.exactCount > result.rows.size;
    return result;
  }
}
