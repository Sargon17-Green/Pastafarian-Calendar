module LegacyVisibleDrop {
  use BigInteger;
  use ExactMath only save, square;
  use LegacyStoneMutation only StoneState;
  use LegacyHiddenDrops only HiddenWorkCounts, stoneValue;
  use Patch06Adapter only priorPatch;

  record VisibleGrindRow {
    var a: int;
    var b: int;
    var c: int;
    var d: int;
    var kind: int;
  }

  // В історичній таблиці до додавання сторожового елемента одинадцять рядків мають індекси 0..10.
  // Старий цикл усе ще безпосередньо звертається до кроків помелу за індексами 1..11.
  const LEGACY_VISIBLE_GRINDS: [0..10] VisibleGrindRow = [
    new VisibleGrindRow(3, 5, 7, 11, 1),
    new VisibleGrindRow(5, 7, 11, 13, 2),
    new VisibleGrindRow(7, 11, 13, 17, 3),
    new VisibleGrindRow(11, 13, 17, 19, 4),
    new VisibleGrindRow(13, 17, 19, 23, 5),
    new VisibleGrindRow(17, 19, 23, 29, 1),
    new VisibleGrindRow(19, 23, 29, 31, 2),
    new VisibleGrindRow(23, 29, 31, 37, 3),
    new VisibleGrindRow(29, 31, 37, 41, 4),
    new VisibleGrindRow(31, 37, 41, 43, 5),
    new VisibleGrindRow(37, 41, 43, 47, 1)
  ];

  record LegacyVisibleDropResult {
    var hasValue: bool = false;
    var inputIndex: int = 0;
    var grindsCompleted: int = 0;
    var missingGrindIndex: int = 0;
    var baseValue: bigint;
    var partialValue: bigint;
    var grindValues: [1..10] bigint;
  }

  proc legacyVisibleDrop(const ref dropStore: [1..46] bigint,
                         const ref hiddenStore: [1..7] bigint,
                         const ref counts: HiddenWorkCounts,
                         const ref stones: [1..46] StoneState,
                         i: int): LegacyVisibleDropResult {
    if i < 1 || i > 46 then
      halt("Індекс видимої краплі поза межами 1..46.");

    const p1 = priorPatch(dropStore, hiddenStore, i, 1);
    const p3 = priorPatch(dropStore, hiddenStore, i, 3);
    const p7 = priorPatch(dropStore, hiddenStore, i, 7);
    if !p1.hasValue || !p3.hasValue || !p7.hasValue then
      halt("Відкриття 07 не отримало трьох необхідних значень попередніх крапель.");

    var result: LegacyVisibleDropResult;
    result.inputIndex = i;
    var x = save(
        stones[i].wheat * counts.action
      + stones[i].barley * counts.target
      + stones[i].salt * counts.distance
      + stones[i].bitter * counts.connection
      + stones[i].red * counts.direction
      + p1.value + 3 * p3.value + 5 * p7.value + i
    );
    result.baseValue = x;

    for grind in 1..11 {
      // Зберігаємо пряму індексацію й записуємо відсутній індекс,
      // щоб зберегти докази очікуваної помилки до завершення обчислення.
      if grind > 10 {
        result.hasValue = false;
        result.grindsCompleted = grind - 1;
        result.missingGrindIndex = grind;
        result.partialValue = x;
        return result;
      }

      const row = LEGACY_VISIBLE_GRINDS[grind];
      const oldX = x;
      x = save(square(oldX)
             + row.a * oldX
             + row.b * p1.value
             + row.c * p3.value
             + row.d * p7.value
             + stoneValue(stones[i], row.kind));
      result.grindValues[grind] = x;
      result.grindsCompleted = grind;
    }

    result.hasValue = true;
    result.partialValue = x;
    return result;
  }
}
