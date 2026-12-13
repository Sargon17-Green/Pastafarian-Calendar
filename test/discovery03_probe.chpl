// DISCOVERY 03. Лише обмежене незалежне дослідження. Прийняття етапу 6 не засвідчує.
// Очікувану відмову фіксуємо тільки за реально відтвореної розбіжності.
use BigInteger;
use Map;
use List;
use ExactMath;
use LegacyRemainder;
use Patch01Adapter;
use LegacyDayTag;
use Patch02Adapter;
use NormativeOracle only CutletPartitionCounter, BoundedCompositionCounter, WeavingCounter;

var checks = 0;
var failures = 0;

proc check(condition: bool, description: string) {
  checks += 1;
  if condition then
    writeln("ГАРАЗД: ", description);
  else {
    failures += 1;
    writeln("ПОМИЛКА: ", description);
  }
}

// Прямий повний перебір. Не викликаємо лічильник перевірюваної реалізації,
// щоб сформувати очікувані трійки. Додатні впорядковані розбиття впорядковуємо лексикографічно
// за першою, потім за другою частиною.
proc probeCutletCompositions(total: int, requiredBoundary: int) {
  var tested: CutletPartitionCounter;
  tested.totalGaps = total;
  tested.slotsTotal = 3;
  tested.requiredBoundary = requiredBoundary;

  var enumerated = 0;
  for first in 1..total {
    for second in 1..total {
      const third = total - first - second;
      if third < 1 then continue;
      if requiredBoundary >= 0 &&
         first != requiredBoundary &&
         first + second != requiredBoundary then continue;

      enumerated += 1;
      const actual = tested.unrank1(new bigint(enumerated));
      check(actual.size == 3 &&
            actual[0] == first &&
            actual[1] == second &&
            actual[2] == third,
            "Котлети: пряма нумерація, N=" + total:string +
            ", B=" + requiredBoundary:string +
            ", ранг=" + enumerated:string);
    }
  }
  check(tested.countAll() == enumerated,
        "Котлети: незалежна потужність N=" + total:string +
        ", B=" + requiredBoundary:string);
}

// Незалежний повний перебір обмежених упорядкованих розбиттів на дві частини.
proc probeBoundedCompositions(total: int, lower: int, upper: int) {
  var tested: BoundedCompositionCounter;
  tested.totalValue = total;
  tested.slotsTotal = 2;
  tested.lo = lower;
  tested.hi = upper;

  var enumerated = 0;
  for first in lower..upper {
    const second = total - first;
    if second < lower || second > upper then continue;
    enumerated += 1;
    const actual = tested.unrank1(new bigint(enumerated));
    check(actual.size == 2 &&
          actual[0] == first && actual[1] == second,
          "Місяці: прямий ранг " + enumerated:string);
  }
  check(tested.countAll() == enumerated,
        "Місяці: незалежна потужність");
}

// Для двох місяців по 4 дні перше відкриття закріплює позицію 0 за місяцем 1,
// а перше закриття закріплює позицію 7 за місяцем 2. Для місяця 1 обираємо ще три
// з позицій 1..6. Отже, маємо C(6,3)=20 допустимих плетінь.
// Для цього перебираємо позиції без використання перевірюваної рекурентної формули.
proc probeWeaving() {
  var lengths = new list(int);
  lengths.pushBack(4);
  lengths.pushBack(4);
  var tested: WeavingCounter;
  tested.lengths = lengths;

  var oracleKeys: map(string, bool);
  var enumerated = 0;
  for a in 1..4 {
    for b in (a + 1)..5 {
      for c in (b + 1)..6 {
        var key = "";
        for position in 0..7 {
          if position == 0 || position == a ||
             position == b || position == c then
            key += "1";
          else
            key += "2";
        }
        oracleKeys.add(key, true);
        enumerated += 1;
      }
    }
  }
  check(enumerated == 20 && oracleKeys.size == 20,
        "Плетиво: незалежна комбінаційна кількість C(6,3)=20");
  check(tested.countAll() == enumerated,
        "Плетиво: DP проти прямого переліку");

  var seen: map(string, bool);
  for rank in 1..enumerated {
    const actual = tested.unrank1(new bigint(rank));
    var key = "";
    for monthId in actual do key += monthId:string;
    check(actual.size == 8 && oracleKeys.contains(key),
          "Плетиво: належність до незалежного набору, ранг=" + rank:string);
    check(!seen.contains(key),
          "Плетиво: відсутність дубля, ранг=" + rank:string);
    if !seen.contains(key) then seen.add(key, true);
    if rank == 1 then
      check(key == "11112222", "Плетиво: перший лексикографічний ранг");
    if rank == enumerated then
      check(key == "12221112", "Плетиво: останній лексикографічний ранг");
  }
  check(seen.size == oracleKeys.size,
        "Плетиво: всі і тільки допустимі перестановки");
}

// Раніше задокументовані сліди дефектів слугують ЛИШЕ для контролю. Новими свідченнями їх не вважаємо.
proc probeHistoricalControls() {
  for multiplier in -2..2 {
    const raw = new bigint(multiplier) * M;
    const legacy = oldRemainder(raw);
    check(legacy == 0 && applyPatch01(legacy) == M,
          "Контроль відкриття 01, множник=" + multiplier:string);
  }
  for delta in -4..4 {
    const day = FOUNDATION_DAY + delta;
    const legacy = oldDayTag(day);
    const distance = if delta < 0 then new bigint(-delta) else new bigint(delta);
    const directOracle = if delta < 0 then 2 * distance else 2 * distance + 1;
    check(applyPatch02(legacy, day) == directOracle,
          "Контроль латки 02, зміщення=" + delta:string);
    check((legacy != directOracle) == (delta >= 0),
          "Контроль історичного сліду 02, зміщення=" + delta:string);
  }
}


// Окрема родина, відмінна від двомісячного прикладу C(6,3). Беремо три місяці
// по чотири дні. Генеруємо кожне слово 4+4+4 в лексикографічному порядку, потім відбираємо
// повні слова за позиціями відкриття й закриття. Для цього не використовуємо
// ані процедури legalMove цієї реалізації, ані стану її динамічного розрахунку.
proc enumerateTripletWeavings(ref positions: [0..11] int,
                              step: int, used1: int, used2: int, used3: int,
                              ref oracle: list(string)) {
  if step == 12 {
    var first: [1..3] int;
    var last: [1..3] int;
    for p in 0..11 {
      const monthId = positions[p];
      if first[monthId] == 0 then first[monthId] = p + 1;
      last[monthId] = p + 1;
    }
    if first[1] < first[2] && first[2] < first[3] &&
       last[1] < last[2] && last[2] < last[3] {
      var key = "";
      for monthId in positions do key += monthId:string;
      oracle.pushBack(key);
    }
    return;
  }
  if used1 < 4 {
    positions[step] = 1;
    enumerateTripletWeavings(positions, step + 1, used1 + 1, used2, used3, oracle);
  }
  if used2 < 4 {
    positions[step] = 2;
    enumerateTripletWeavings(positions, step + 1, used1, used2 + 1, used3, oracle);
  }
  if used3 < 4 {
    positions[step] = 3;
    enumerateTripletWeavings(positions, step + 1, used1, used2, used3 + 1, oracle);
  }
}

proc probeThreeMonthWeaving() {
  var lengths = new list(int);
  for monthId in 1..3 do lengths.pushBack(4);
  var tested: WeavingCounter;
  tested.lengths = lengths;

  var positions: [0..11] int;
  var independentOracle = new list(string);
  enumerateTripletWeavings(positions, 0, 0, 0, 0, independentOracle);

  check(independentOracle.size == 1301,
        "Три місяці: прямий повний перелік 4+4+4 дає 1301");
  check(tested.countAll() == independentOracle.size,
        "Три місяці: кількість DP збігається з прямим переліком");
  for index0 in independentOracle.indices {
    const rank = index0 + 1;
    const actual = tested.unrank1(new bigint(rank));
    var key = "";
    for monthId in actual do key += monthId:string;
    check(actual.size == 12 && key == independentOracle[index0],
          "Три місяці: незалежний лексикографічний ранг=" + rank:string);
  }
}


// Окрема асиметрична родина місяців 2+3+4. Безпосередньо перебираємо всі повні слова.
// Не виводити еталон із методів WeavingCounter.legalMove/countState/unrank1.
// Допустимість визначають порядки перших та останніх появ різних місяців.
proc enumerateUnequalTriplets(ref positions: [0..8] int,
                              step: int, used1: int, used2: int, used3: int,
                              ref candidateCount: int,
                              ref oracle: list(string)) {
  if step == 9 {
    candidateCount += 1;
    var first: [1..3] int;
    var last: [1..3] int;
    for p in 0..8 {
      const monthId = positions[p];
      if first[monthId] == 0 then first[monthId] = p + 1;
      last[monthId] = p + 1;
    }
    if first[1] < first[2] && first[2] < first[3] &&
       last[1] < last[2] && last[2] < last[3] {
      var key = "";
      for monthId in positions do key += monthId:string;
      oracle.pushBack(key);
    }
    return;
  }
  if used1 < 2 {
    positions[step] = 1;
    enumerateUnequalTriplets(positions, step + 1, used1 + 1,
                             used2, used3, candidateCount, oracle);
  }
  if used2 < 3 {
    positions[step] = 2;
    enumerateUnequalTriplets(positions, step + 1, used1,
                             used2 + 1, used3, candidateCount, oracle);
  }
  if used3 < 4 {
    positions[step] = 3;
    enumerateUnequalTriplets(positions, step + 1, used1,
                             used2, used3 + 1, candidateCount, oracle);
  }
}

proc probeUnequalThreeMonthWeaving() {
  var lengths = new list(int);
  lengths.pushBack(2);
  lengths.pushBack(3);
  lengths.pushBack(4);
  var tested: WeavingCounter;
  tested.lengths = lengths;

  var positions: [0..8] int;
  var independentOracle = new list(string);
  var candidates = 0;
  enumerateUnequalTriplets(positions, 0, 0, 0, 0,
                           candidates, independentOracle);

  check(candidates == 1260,
        "Нерівні місяці: повний перелік 2+3+4 має 1260 слів");
  check(independentOracle.size == 50,
        "Нерівні місяці: 50 законних слів за порядками відкриття і закриття");
  check(tested.countAll() == independentOracle.size,
        "Нерівні місяці: DP потужність проти прямого переліку");
  for index0 in independentOracle.indices {
    const rank = index0 + 1;
    const actual = tested.unrank1(new bigint(rank));
    var key = "";
    for monthId in actual do key += monthId:string;
    check(actual.size == 9 && key == independentOracle[index0],
          "Нерівні місяці: незалежний лексикографічний ранг=" + rank:string);
  }
}


// Чотири різні місяці по два дні. Безпосередньо перебираємо всі 8!/(2!)^4=2520
// слів мультимножини. Слово допустиме лише тоді, коли
// перші й останні появи місяців відбуваються в порядку 1,2,3,4.
// За двох появ кожного місяця незалежний підрахунок допустимих слів дає
// Catalan(4) = binomial(8,4) - binomial(8,3) = 14.
// Для побудови еталона не використовуємо переходів WeavingCounter.
proc enumerateFourShortMonthWeavings(ref positions: [0..7] int,
                                     step: int,
                                     used1: int, used2: int,
                                     used3: int, used4: int,
                                     ref candidateCount: int,
                                     ref oracle: list(string)) {
  if step == 8 {
    candidateCount += 1;
    var first: [1..4] int;
    var last: [1..4] int;
    for p in 0..7 {
      const monthId = positions[p];
      if first[monthId] == 0 then first[monthId] = p + 1;
      last[monthId] = p + 1;
    }
    if first[1] < first[2] && first[2] < first[3] && first[3] < first[4] &&
       last[1] < last[2] && last[2] < last[3] && last[3] < last[4] {
      var key = "";
      for monthId in positions do key += monthId:string;
      oracle.pushBack(key);
    }
    return;
  }

  if used1 < 2 {
    positions[step] = 1;
    enumerateFourShortMonthWeavings(positions, step + 1,
                                    used1 + 1, used2, used3, used4,
                                    candidateCount, oracle);
  }
  if used2 < 2 {
    positions[step] = 2;
    enumerateFourShortMonthWeavings(positions, step + 1,
                                    used1, used2 + 1, used3, used4,
                                    candidateCount, oracle);
  }
  if used3 < 2 {
    positions[step] = 3;
    enumerateFourShortMonthWeavings(positions, step + 1,
                                    used1, used2, used3 + 1, used4,
                                    candidateCount, oracle);
  }
  if used4 < 2 {
    positions[step] = 4;
    enumerateFourShortMonthWeavings(positions, step + 1,
                                    used1, used2, used3, used4 + 1,
                                    candidateCount, oracle);
  }
}

proc probeFourShortMonthWeavings() {
  var lengths = new list(int);
  for monthId in 1..4 do lengths.pushBack(2);
  var tested: WeavingCounter;
  tested.lengths = lengths;

  var positions: [0..7] int;
  var independentOracle = new list(string);
  var candidates = 0;
  enumerateFourShortMonthWeavings(positions, 0, 0, 0, 0, 0,
                                  candidates, independentOracle);

  check(candidates == 2520,
        "Чотири місяці: усі 2520 мультимножинних слів 2+2+2+2");
  check(independentOracle.size == 14,
        "Чотири місяці: незалежна кількість Catalan(4)=14");
  check(tested.countAll() == independentOracle.size,
        "Чотири місяці: DP-потужність проти прямого переліку");
  for index0 in independentOracle.indices {
    const rank = index0 + 1;
    const actual = tested.unrank1(new bigint(rank));
    var key = "";
    for monthId in actual do key += monthId:string;
    check(actual.size == 8 && key == independentOracle[index0],
          "Чотири місяці: незалежний лексикографічний ранг=" + rank:string);
  }
}



// Незалежна асиметрична чотиримісячна родина 2+2+3+3. Еталон будуємо
// повним лексикографічним перебором слів із подальшим незалежним
// відбором за першими й останніми появами. Виробничих динамічних переходів не використовуємо.
proc enumerateFourUnequalMonthWeavings(ref positions: [0..9] int,
                                       step: int,
                                       used1: int, used2: int,
                                       used3: int, used4: int,
                                       ref candidateCount: int,
                                       ref oracle: list(string)) {
  if step == 10 {
    candidateCount += 1;
    var first: [1..4] int;
    var last: [1..4] int;
    for p in 0..9 {
      const monthId = positions[p];
      if first[monthId] == 0 then first[monthId] = p + 1;
      last[monthId] = p + 1;
    }
    if first[1] < first[2] && first[2] < first[3] && first[3] < first[4] &&
       last[1] < last[2] && last[2] < last[3] && last[3] < last[4] {
      var key = "";
      for monthId in positions do key += monthId:string;
      oracle.pushBack(key);
    }
    return;
  }
  if used1 < 2 {
    positions[step] = 1;
    enumerateFourUnequalMonthWeavings(positions, step + 1,
                                      used1 + 1, used2, used3, used4,
                                      candidateCount, oracle);
  }
  if used2 < 2 {
    positions[step] = 2;
    enumerateFourUnequalMonthWeavings(positions, step + 1,
                                      used1, used2 + 1, used3, used4,
                                      candidateCount, oracle);
  }
  if used3 < 3 {
    positions[step] = 3;
    enumerateFourUnequalMonthWeavings(positions, step + 1,
                                      used1, used2, used3 + 1, used4,
                                      candidateCount, oracle);
  }
  if used4 < 3 {
    positions[step] = 4;
    enumerateFourUnequalMonthWeavings(positions, step + 1,
                                      used1, used2, used3, used4 + 1,
                                      candidateCount, oracle);
  }
}

proc probeFourUnequalMonthWeavings() {
  var lengths = new list(int);
  lengths.pushBack(2);
  lengths.pushBack(2);
  lengths.pushBack(3);
  lengths.pushBack(3);
  var tested: WeavingCounter;
  tested.lengths = lengths;

  var positions: [0..9] int;
  var independentOracle = new list(string);
  var candidates = 0;
  enumerateFourUnequalMonthWeavings(positions, 0, 0, 0, 0, 0,
                                    candidates, independentOracle);

  check(candidates == 25200,
        "Чотири нерівні місяці: прямий перелік 25200 слів 2+2+3+3");
  check(independentOracle.size == 97,
        "Чотири нерівні місяці: 97 законних слів за першими й останніми входженнями");
  check(tested.countAll() == independentOracle.size,
        "Чотири нерівні місяці: потужність DP проти прямого переліку");
  for index0 in independentOracle.indices {
    const rank = index0 + 1;
    const actual = tested.unrank1(new bigint(rank));
    var key = "";
    for monthId in actual do key += monthId:string;
    check(actual.size == 10 && key == independentOracle[index0],
          "Чотири нерівні місяці: незалежний лексикографічний ранг=" + rank:string);
  }
}


// Незалежна чотиримісячна родина 2+3+3+2. Повні слова будуємо
// у лексикографічному порядку за залишковими кратностями. Допустимість визначаємо лише
// за першими й останніми появами у завершеному слові. Під час побудови впорядкованого
// еталонного переліку не використовуємо перевірюваного механізму динамічного програмування.
proc enumerateFourBridgeMonthWeavings(ref positions: [0..9] int,
                                      step: int,
                                      used1: int, used2: int,
                                      used3: int, used4: int,
                                      ref candidateCount: int,
                                      ref oracle: list(string)) {
  if step == 10 {
    candidateCount += 1;
    var first: [1..4] int;
    var last: [1..4] int;
    for p in 0..9 {
      const monthId = positions[p];
      if first[monthId] == 0 then first[monthId] = p + 1;
      last[monthId] = p + 1;
    }
    if first[1] < first[2] && first[2] < first[3] && first[3] < first[4] &&
       last[1] < last[2] && last[2] < last[3] && last[3] < last[4] {
      var key = "";
      for monthId in positions do key += monthId:string;
      oracle.pushBack(key);
    }
    return;
  }
  if used1 < 2 {
    positions[step] = 1;
    enumerateFourBridgeMonthWeavings(positions, step + 1,
                                     used1 + 1, used2, used3, used4,
                                     candidateCount, oracle);
  }
  if used2 < 3 {
    positions[step] = 2;
    enumerateFourBridgeMonthWeavings(positions, step + 1,
                                     used1, used2 + 1, used3, used4,
                                     candidateCount, oracle);
  }
  if used3 < 3 {
    positions[step] = 3;
    enumerateFourBridgeMonthWeavings(positions, step + 1,
                                     used1, used2, used3 + 1, used4,
                                     candidateCount, oracle);
  }
  if used4 < 2 {
    positions[step] = 4;
    enumerateFourBridgeMonthWeavings(positions, step + 1,
                                     used1, used2, used3, used4 + 1,
                                     candidateCount, oracle);
  }
}

proc probeFourBridgeMonthWeavings() {
  var lengths = new list(int);
  lengths.pushBack(2);
  lengths.pushBack(3);
  lengths.pushBack(3);
  lengths.pushBack(2);
  var tested: WeavingCounter;
  tested.lengths = lengths;

  var positions: [0..9] int;
  var independentOracle = new list(string);
  var candidates = 0;
  enumerateFourBridgeMonthWeavings(positions, 0, 0, 0, 0, 0,
                                   candidates, independentOracle);

  check(candidates == 25200,
        "Чотири місяці 2+3+3+2: прямий перелік 25200 слів");
  check(independentOracle.size == 126,
        "Чотири місяці 2+3+3+2: незалежні 126 законних слів");
  check(tested.countAll() == independentOracle.size,
        "Чотири місяці 2+3+3+2: потужність DP проти повного переліку");
  for index0 in independentOracle.indices {
    const rank = index0 + 1;
    const actual = tested.unrank1(new bigint(rank));
    var key = "";
    for monthId in actual do key += monthId:string;
    check(actual.size == 10 && key == independentOracle[index0],
          "Чотири місяці 2+3+3+2: незалежний лексикографічний ранг=" + rank:string);
  }
}


// Чотиримісячна родина 3+2+3+2. Очікуваний перелік отримуємо
// лексикографічним перебором мультимножини та перевіркою відкриттів і закриттів у готових словах,
// без звернення до виробничого динамічного лічильника чи його переходів legalMove.
proc enumerateFourInnerMonthWeavings(ref positions: [0..9] int,
                                     step: int,
                                     used1: int, used2: int,
                                     used3: int, used4: int,
                                     ref candidateCount: int,
                                     ref oracle: list(string)) {
  if step == 10 {
    candidateCount += 1;
    var first: [1..4] int;
    var last: [1..4] int;
    for p in 0..9 {
      const monthId = positions[p];
      if first[monthId] == 0 then first[monthId] = p + 1;
      last[monthId] = p + 1;
    }
    if first[1] < first[2] && first[2] < first[3] && first[3] < first[4] &&
       last[1] < last[2] && last[2] < last[3] && last[3] < last[4] {
      var key = "";
      for monthId in positions do key += monthId:string;
      oracle.pushBack(key);
    }
    return;
  }

  if used1 < 3 {
    positions[step] = 1;
    enumerateFourInnerMonthWeavings(positions, step + 1,
                                    used1 + 1, used2, used3, used4,
                                    candidateCount, oracle);
  }
  if used2 < 2 {
    positions[step] = 2;
    enumerateFourInnerMonthWeavings(positions, step + 1,
                                    used1, used2 + 1, used3, used4,
                                    candidateCount, oracle);
  }
  if used3 < 3 {
    positions[step] = 3;
    enumerateFourInnerMonthWeavings(positions, step + 1,
                                    used1, used2, used3 + 1, used4,
                                    candidateCount, oracle);
  }
  if used4 < 2 {
    positions[step] = 4;
    enumerateFourInnerMonthWeavings(positions, step + 1,
                                    used1, used2, used3, used4 + 1,
                                    candidateCount, oracle);
  }
}

proc probeFourInnerMonthWeavings() {
  var lengths = new list(int);
  lengths.pushBack(3);
  lengths.pushBack(2);
  lengths.pushBack(3);
  lengths.pushBack(2);
  var tested: WeavingCounter;
  tested.lengths = lengths;

  var positions: [0..9] int;
  var independentOracle = new list(string);
  var candidates = 0;
  enumerateFourInnerMonthWeavings(positions, 0, 0, 0, 0, 0,
                                  candidates, independentOracle);

  check(candidates == 25200,
        "Чотири місяці 3+2+3+2: прямий перелік 25200 слів");
  check(independentOracle.size == 87,
        "Чотири місяці 3+2+3+2: незалежні 87 законних слів");
  check(tested.countAll() == independentOracle.size,
        "Чотири місяці 3+2+3+2: потужність DP проти повного переліку");
  for index0 in independentOracle.indices {
    const rank = index0 + 1;
    const actual = tested.unrank1(new bigint(rank));
    var key = "";
    for monthId in actual do key += monthId:string;
    check(actual.size == 10 && key == independentOracle[index0],
          "Чотири місяці 3+2+3+2: незалежний лексикографічний ранг=" + rank:string);
  }
}



// Нова довша асиметрична чотиримісячна родина з довжинами 2+3+4+2.
// Очікувані ранги отримуємо повним лексикографічним перебором слів мультимножини.
// Кожне *завершене* слово незалежно перевіряємо за позиціями перших
// та останніх появ. Виробнича рекурентна формула WeavingCounter не бере участі в побудові еталона.
proc enumerateFourExpandedMonthWeavings(ref positions: [0..10] int,
                                        step: int,
                                        used1: int, used2: int,
                                        used3: int, used4: int,
                                        ref candidateCount: int,
                                        ref oracle: list(string)) {
  if step == 11 {
    candidateCount += 1;
    var first: [1..4] int;
    var last: [1..4] int;
    for p in 0..10 {
      const monthId = positions[p];
      if first[monthId] == 0 then first[monthId] = p + 1;
      last[monthId] = p + 1;
    }
    if first[1] < first[2] && first[2] < first[3] && first[3] < first[4] &&
       last[1] < last[2] && last[2] < last[3] && last[3] < last[4] {
      var key = "";
      for monthId in positions do key += monthId:string;
      oracle.pushBack(key);
    }
    return;
  }
  if used1 < 2 {
    positions[step] = 1;
    enumerateFourExpandedMonthWeavings(positions, step + 1,
                                       used1 + 1, used2, used3, used4,
                                       candidateCount, oracle);
  }
  if used2 < 3 {
    positions[step] = 2;
    enumerateFourExpandedMonthWeavings(positions, step + 1,
                                       used1, used2 + 1, used3, used4,
                                       candidateCount, oracle);
  }
  if used3 < 4 {
    positions[step] = 3;
    enumerateFourExpandedMonthWeavings(positions, step + 1,
                                       used1, used2, used3 + 1, used4,
                                       candidateCount, oracle);
  }
  if used4 < 2 {
    positions[step] = 4;
    enumerateFourExpandedMonthWeavings(positions, step + 1,
                                       used1, used2, used3, used4 + 1,
                                       candidateCount, oracle);
  }
}

proc probeFourExpandedMonthWeavings() {
  var lengths = new list(int);
  lengths.pushBack(2);
  lengths.pushBack(3);
  lengths.pushBack(4);
  lengths.pushBack(2);
  var tested: WeavingCounter;
  tested.lengths = lengths;

  var positions: [0..10] int;
  var independentOracle = new list(string);
  var candidates = 0;
  enumerateFourExpandedMonthWeavings(positions, 0, 0, 0, 0, 0,
                                     candidates, independentOracle);

  check(candidates == 69300,
        "Чотири місяці 2+3+4+2: усі 69300 повних слів");
  check(independentOracle.size == 305,
        "Чотири місяці 2+3+4+2: незалежні 305 законних слів");
  check(tested.countAll() == independentOracle.size,
        "Чотири місяці 2+3+4+2: потужність DP проти незалежного переліку");
  for index0 in independentOracle.indices {
    const rank = index0 + 1;
    const actual = tested.unrank1(new bigint(rank));
    var key = "";
    for monthId in actual do key += monthId:string;
    check(actual.size == 11 && key == independentOracle[index0],
          "Чотири місяці 2+3+4+2: незалежний ранг=" + rank:string);
  }
}

// Окремо додаємо п’ятий вимір. Беремо п’ять місяців по два дні.
// Будуємо повні слова в лексикографічному порядку за залишковими кратностями.
// Лише після завершення відбираємо слова за зростанням перших і останніх появ. Очікуваний
// еталон не викликає виробничих переходів динамічного програмування чи unrank1.
proc enumerateFiveShortMonthWeavings(ref positions: [0..9] int,
                                     step: int,
                                     ref used: [1..5] int,
                                     ref candidateCount: int,
                                     ref oracle: list(string)) {
  if step == 10 {
    candidateCount += 1;
    var first: [1..5] int;
    var last: [1..5] int;
    for p in 0..9 {
      const monthId = positions[p];
      if first[monthId] == 0 then first[monthId] = p + 1;
      last[monthId] = p + 1;
    }
    var legal = true;
    for monthId in 1..4 {
      if first[monthId] >= first[monthId + 1] ||
         last[monthId] >= last[monthId + 1] then legal = false;
    }
    if legal {
      var key = "";
      for monthId in positions do key += monthId:string;
      oracle.pushBack(key);
    }
    return;
  }
  for monthId in 1..5 {
    if used[monthId] >= 2 then continue;
    positions[step] = monthId;
    used[monthId] += 1;
    enumerateFiveShortMonthWeavings(positions, step + 1, used,
                                    candidateCount, oracle);
    used[monthId] -= 1;
  }
}

proc probeFiveShortMonthWeavings() {
  var lengths = new list(int);
  for monthId in 1..5 do lengths.pushBack(2);
  var tested: WeavingCounter;
  tested.lengths = lengths;

  var positions: [0..9] int;
  var used: [1..5] int;
  var independentOracle = new list(string);
  var candidates = 0;
  enumerateFiveShortMonthWeavings(positions, 0, used,
                                  candidates, independentOracle);

  check(candidates == 113400,
        "П'ять місяців 2+2+2+2+2: повний перелік 113400 слів");
  check(independentOracle.size == 42,
        "П'ять місяців 2+2+2+2+2: 42 законних слова, Catalan(5)");
  check(tested.countAll() == independentOracle.size,
        "П'ять місяців: потужність DP проти прямого переліку");
  for index0 in independentOracle.indices {
    const rank = index0 + 1;
    const actual = tested.unrank1(new bigint(rank));
    var key = "";
    for monthId in actual do key += monthId:string;
    check(actual.size == 10 && key == independentOracle[index0],
          "П'ять місяців: незалежний лексикографічний ранг=" + rank:string);
  }
}


// П’ять місяців неоднакової довжини 2+2+2+2+3 (11 позицій).
// Незалежний еталон. Перебираємо повні слова мультимножини в лексикографічному порядку,
// потім відбираємо їх за порядком перших і останніх появ. Виробничі динамічні
// переходи не використовуємо для побудови очікуваної послідовності слів.
proc enumerateFiveUnequalMonthWeavings(ref positions: [0..10] int,
                                       step: int,
                                       ref used: [1..5] int,
                                       ref candidateCount: int,
                                       ref oracle: list(string)) {
  if step == 11 {
    candidateCount += 1;
    var first: [1..5] int;
    var last: [1..5] int;
    for p in 0..10 {
      const monthId = positions[p];
      if first[monthId] == 0 then first[monthId] = p + 1;
      last[monthId] = p + 1;
    }
    var legal = true;
    for monthId in 1..4 {
      if first[monthId] >= first[monthId + 1] ||
         last[monthId] >= last[monthId + 1] then legal = false;
    }
    if legal {
      var key = "";
      for monthId in positions do key += monthId:string;
      oracle.pushBack(key);
    }
    return;
  }
  for monthId in 1..5 {
    const limit = if monthId == 5 then 3 else 2;
    if used[monthId] >= limit then continue;
    positions[step] = monthId;
    used[monthId] += 1;
    enumerateFiveUnequalMonthWeavings(positions, step + 1, used,
                                      candidateCount, oracle);
    used[monthId] -= 1;
  }
}

proc probeFiveUnequalMonthWeavings() {
  var lengths = new list(int);
  for monthId in 1..4 do lengths.pushBack(2);
  lengths.pushBack(3);
  var tested: WeavingCounter;
  tested.lengths = lengths;

  var positions: [0..10] int;
  var used: [1..5] int;
  var independentOracle = new list(string);
  var candidates = 0;
  enumerateFiveUnequalMonthWeavings(positions, 0, used,
                                    candidates, independentOracle);

  check(candidates == 415800,
        "П'ять місяців 2+2+2+2+3: усі 415800 мультимножинних слів");
  check(independentOracle.size == 90,
        "П'ять місяців 2+2+2+2+3: 90 слів з правильними межами");
  check(tested.countAll() == independentOracle.size,
        "П'ять місяців 2+2+2+2+3: потужність DP проти незалежного переліку");
  for index0 in independentOracle.indices {
    const rank = index0 + 1;
    const actual = tested.unrank1(new bigint(rank));
    var key = "";
    for monthId in actual do key += monthId:string;
    check(actual.size == 11 && key == independentOracle[index0],
          "П'ять місяців 2+2+2+2+3: лексикографічний ранг=" + rank:string);
  }
}


// Незалежна п’ятимісячна проба з триденним місяцем на четвертій позиції.
// Довжини 2+2+2+3+2 (11 позицій). Еталон рекурсивно перебирає
// усі *повні* слова мультимножини в лексикографічному порядку, а потім звіряє порядок
// перших та останніх появ. Не використовуємо виробничі переходи динамічного програмування,
// значення з кешу чи відновлення за рангом для побудови еталона.
proc enumerateFiveMiddleUnequalMonthWeavings(ref positions: [0..10] int,
                                             step: int,
                                             ref used: [1..5] int,
                                             ref candidateCount: int,
                                             ref oracle: list(string)) {
  if step == 11 {
    candidateCount += 1;
    var first: [1..5] int;
    var last: [1..5] int;
    for p in 0..10 {
      const monthId = positions[p];
      if first[monthId] == 0 then first[monthId] = p + 1;
      last[monthId] = p + 1;
    }
    var legal = true;
    for monthId in 1..4 {
      if first[monthId] >= first[monthId + 1] ||
         last[monthId] >= last[monthId + 1] then legal = false;
    }
    if legal {
      var key = "";
      for monthId in positions do key += monthId:string;
      oracle.pushBack(key);
    }
    return;
  }
  for monthId in 1..5 {
    const limit = if monthId == 4 then 3 else 2;
    if used[monthId] >= limit then continue;
    positions[step] = monthId;
    used[monthId] += 1;
    enumerateFiveMiddleUnequalMonthWeavings(positions, step + 1, used,
                                            candidateCount, oracle);
    used[monthId] -= 1;
  }
}

proc probeFiveMiddleUnequalMonthWeavings() {
  var lengths = new list(int);
  for monthId in 1..5 do lengths.pushBack(if monthId == 4 then 3 else 2);
  var tested: WeavingCounter;
  tested.lengths = lengths;

  var positions: [0..10] int;
  var used: [1..5] int;
  var independentOracle = new list(string);
  var candidates = 0;
  enumerateFiveMiddleUnequalMonthWeavings(positions, 0, used,
                                          candidates, independentOracle);

  check(candidates == 415800,
        "П'ять місяців 2+2+2+3+2: усі 415800 повних слів");
  check(independentOracle.size == 124,
        "П'ять місяців 2+2+2+3+2: 124 допустимі слова");
  check(tested.countAll() == independentOracle.size,
        "П'ять місяців 2+2+2+3+2: DP проти незалежного переліку");
  for index0 in independentOracle.indices {
    const rank = index0 + 1;
    const actual = tested.unrank1(new bigint(rank));
    var key = "";
    for monthId in actual do key += monthId:string;
    check(actual.size == 11 && key == independentOracle[index0],
          "П'ять місяців 2+2+2+3+2: лексикографічний ранг=" + rank:string);
  }
}


// Незалежна п’ятимісячна родина з триденним місяцем на третій позиції.
// Довжини 2+2+3+2+2 (11 позицій). Генеруємо кожне повне слово мультимножини
// в лексикографічному порядку, далі відбираємо за порядком перших і останніх появ. Еталон
// не використовує виробничих динамічних переходів, кешованих кількостей чи відновлення за рангом.
proc enumerateFiveInnerUnequalMonthWeavings(ref positions: [0..10] int,
                                            step: int,
                                            ref used: [1..5] int,
                                            ref candidateCount: int,
                                            ref oracle: list(string)) {
  if step == 11 {
    candidateCount += 1;
    var first: [1..5] int;
    var last: [1..5] int;
    for p in 0..10 {
      const monthId = positions[p];
      if first[monthId] == 0 then first[monthId] = p + 1;
      last[monthId] = p + 1;
    }
    var legal = true;
    for monthId in 1..4 {
      if first[monthId] >= first[monthId + 1] ||
         last[monthId] >= last[monthId + 1] then legal = false;
    }
    if legal {
      var key = "";
      for monthId in positions do key += monthId:string;
      oracle.pushBack(key);
    }
    return;
  }
  for monthId in 1..5 {
    const limit = if monthId == 3 then 3 else 2;
    if used[monthId] >= limit then continue;
    positions[step] = monthId;
    used[monthId] += 1;
    enumerateFiveInnerUnequalMonthWeavings(positions, step + 1, used,
                                           candidateCount, oracle);
    used[monthId] -= 1;
  }
}

proc probeFiveInnerUnequalMonthWeavings() {
  var lengths = new list(int);
  for monthId in 1..5 do lengths.pushBack(if monthId == 3 then 3 else 2);
  var tested: WeavingCounter;
  tested.lengths = lengths;

  var positions: [0..10] int;
  var used: [1..5] int;
  var independentOracle = new list(string);
  var candidates = 0;
  enumerateFiveInnerUnequalMonthWeavings(positions, 0, used,
                                         candidates, independentOracle);

  check(candidates == 415800,
        "П'ять місяців 2+2+3+2+2: усі 415800 повних слів");
  check(independentOracle.size == 134,
        "П'ять місяців 2+2+3+2+2: 134 допустимі слова");
  check(tested.countAll() == independentOracle.size,
        "П'ять місяців 2+2+3+2+2: DP проти незалежного переліку");
  for index0 in independentOracle.indices {
    const rank = index0 + 1;
    const actual = tested.unrank1(new bigint(rank));
    var key = "";
    for monthId in actual do key += monthId:string;
    check(actual.size == 11 && key == independentOracle[index0],
          "П'ять місяців 2+2+3+2+2: лексикографічний ранг=" + rank:string);
  }
}

// Незалежний чотиримісний оракул: усі 3^4=81 кортежі в [2,4]^4.
// Суми 7..17 включають обидві порожні межі; коефіцієнти
// (1+x+x^2)^4: 1,4,10,16,19,16,10,4,1 (суми 8..16).
// Прямий лексикографічний перебір не використовує DP для еталону.
// 81 порівняння рангів + 11 потужностей = 92 нові твердження.
// Очікуємо загалом 2610. Успіху нативної перевірки й історичного дефекту не засвідчує.
proc probeFourSlotBoundedCompositions() {
  for total in 7..17 {
    var tested: BoundedCompositionCounter;
    tested.totalValue = total;
    tested.slotsTotal = 4;
    tested.lo = 2;
    tested.hi = 4;
    var enumerated = 0;
    for a in 2..4 {
      for b in 2..4 {
        for c in 2..4 {
          for d in 2..4 {
            if a+b+c+d != total then continue;
            enumerated += 1;
            const actual = tested.unrank1(new bigint(enumerated));
            check(actual.size == 4 && actual[0] == a &&
                  actual[1] == b && actual[2] == c && actual[3] == d,
                  "Чотири частини: сума=" + total:string +
                  ", ранг=" + enumerated:string);
          }
        }
      }
    }
    check(tested.countAll() == enumerated,
          "Чотири частини: незалежна потужність, сума=" + total:string);
  }
}

// Незалежний оракул чотирьох додатних частин: три роздільники
// серед 1..N-1. Ранги лексикографічні за трійкою роздільників,
// що еквівалентно порядку частин. B=-1 або внутрішня межа.
// N=3..10: 52 родини, 840 рангів, 892 нові твердження.
// Потужності C(N-1,3) без межі та C(N-2,2) з межею
// (нуль для N<4) незалежно звірено з прямим перебором кортежів.
// Це дослідження, не історичний дефект і не приймання Stage 6.
proc probeFourCutletPartitions() {
  for total in 3..10 {
    for boundary in -1..(total-1) {
      if boundary == 0 then continue;
      var tested: CutletPartitionCounter;
      tested.totalGaps = total;
      tested.slotsTotal = 4;
      tested.requiredBoundary = boundary;
      var enumerated = 0;
      for i in 1..(total-3) {
        for j in (i+1)..(total-2) {
          for k in (j+1)..(total-1) {
            if boundary >= 0 && boundary != i &&
               boundary != j && boundary != k then continue;
            enumerated += 1;
            const actual = tested.unrank1(new bigint(enumerated));
            check(actual.size == 4 && actual[0] == i &&
                  actual[1] == j-i && actual[2] == k-j &&
                  actual[3] == total-k,
                  "Чотири котлети: N=" + total:string +
                  ", B=" + boundary:string + ", ранг=" + enumerated:string);
          }
        }
      }
      check(tested.countAll() == enumerated,
            "Чотири котлети: потужність N=" + total:string +
            ", B=" + boundary:string);
    }
  }
}

// П'ять частин у [1,3], суми 4..16 включно з неможливими.
// Незалежні коефіцієнти (x+x^2+x^3)^5:
// 0,1,5,15,30,45,51,45,30,15,5,1,0.
// Прямий перебір 243 кортежів, 13 потужностей, 256 тверджень.
// Лише дослідження; не свідок історичного дефекту і не Stage 6.
proc probeFiveSlotBoundedCompositions() {
  for total in 4..16 {
    var tested: BoundedCompositionCounter;
    tested.totalValue = total;
    tested.slotsTotal = 5;
    tested.lo = 1;
    tested.hi = 3;
    var enumerated = 0;
    for a in 1..3 {
      for b in 1..3 {
        for c in 1..3 {
          for d in 1..3 {
            for e in 1..3 {
              if a+b+c+d+e != total then continue;
              enumerated += 1;
              const actual = tested.unrank1(new bigint(enumerated));
              check(actual.size == 5 && actual[0] == a &&
                    actual[1] == b && actual[2] == c &&
                    actual[3] == d && actual[4] == e,
                    "П'ять частин: сума=" + total:string +
                    ", ранг=" + enumerated:string);
            }
          }
        }
      }
    }
    check(tested.countAll() == enumerated,
          "П'ять частин: незалежна потужність, сума=" + total:string);
  }
}

// П'ять додатних частин, N=4..10, усі внутрішні межі та -1.
// Незалежний перелік чотирьох роздільників, не DP.
// 49 родин, 1260 рангів, 1309 тверджень; очікувано 5067 загалом.
// C(N-1,4) без межі, C(N-2,3) із межею; нуль при N<5.
// Лише дослідження, не історичний свідок і не Stage 6.
proc probeFiveCutletPartitions() {
  for total in 4..10 {
    for boundary in -1..(total-1) {
      if boundary == 0 then continue;
      var tested: CutletPartitionCounter;
      tested.totalGaps = total;
      tested.slotsTotal = 5;
      tested.requiredBoundary = boundary;
      var enumerated = 0;
      for i in 1..(total-4) {
        for j in (i+1)..(total-3) {
          for k in (j+1)..(total-2) {
            for m in (k+1)..(total-1) {
              if boundary >= 0 && boundary != i && boundary != j &&
                 boundary != k && boundary != m then continue;
              enumerated += 1;
              const actual = tested.unrank1(new bigint(enumerated));
              check(actual.size == 5 && actual[0] == i &&
                    actual[1] == j-i && actual[2] == k-j &&
                    actual[3] == m-k && actual[4] == total-m,
                    "П'ять котлет: N=" + total:string +
                    ", B=" + boundary:string + ", ранг=" + enumerated:string);
            }
          }
        }
      }
      check(tested.countAll() == enumerated,
            "П'ять котлет: потужність N=" + total:string +
            ", B=" + boundary:string);
    }
  }
}

// Шість частин у [2,4], суми 11..25, включно з двома порожніми.
// Незалежний оракул: лексикографічний перебір 3^6=729 кортежів.
// Коефіцієнти (1+x+x^2)^6 для сум 12..24:
// 1,6,21,50,90,126,141,126,90,50,21,6,1.
// 729 рангів + 15 потужностей = 744 твердження; очікувано 5811 загалом.
// Дослідження не засвідчує успіху нативної перевірки, історичного дефекту чи прийняття етапу 6.
proc probeSixSlotBoundedCompositions() {
  for total in 11..25 {
    var tested: BoundedCompositionCounter;
    tested.totalValue = total;
    tested.slotsTotal = 6;
    tested.lo = 2;
    tested.hi = 4;
    var enumerated = 0;
    for a in 2..4 {
      for b in 2..4 {
        for c in 2..4 {
          for d in 2..4 {
            for e in 2..4 {
              for f in 2..4 {
                if a+b+c+d+e+f != total then continue;
                enumerated += 1;
                const actual = tested.unrank1(new bigint(enumerated));
                check(actual.size == 6 && actual[0] == a &&
                      actual[1] == b && actual[2] == c &&
                      actual[3] == d && actual[4] == e && actual[5] == f,
                      "Шість частин: сума=" + total:string +
                      ", ранг=" + enumerated:string);
              }
            }
          }
        }
      }
    }
    check(tested.countAll() == enumerated,
          "Шість частин: незалежна потужність, сума=" + total:string);
  }
}

// Шість додатних частин: N=5..10, B=-1 або кожна внутрішня межа.
// Незалежний оракул: п'ять строго зростаючих роздільників у 1..N-1.
// Повні лексикографічні списки звірено також прямим перебором кортежів.
// C(N-1,5) без межі, C(N-2,4) з межею; нуль при N<6.
// 45 родин, 1260 рангів, 1305 тверджень; очікувано 7116 загалом.
// Лише дослідження. Історичного свідчення дефекту й прийняття етапу 6 не засвідчує.
proc probeSixCutletPartitions() {
  for total in 5..10 {
    for boundary in -1..(total-1) {
      if boundary == 0 then continue;
      var tested: CutletPartitionCounter;
      tested.totalGaps = total;
      tested.slotsTotal = 6;
      tested.requiredBoundary = boundary;
      var enumerated = 0;
      for i in 1..(total-5) {
        for j in (i+1)..(total-4) {
          for k in (j+1)..(total-3) {
            for m in (k+1)..(total-2) {
              for p in (m+1)..(total-1) {
                if boundary >= 0 && boundary != i && boundary != j &&
                   boundary != k && boundary != m && boundary != p then continue;
                enumerated += 1;
                const actual = tested.unrank1(new bigint(enumerated));
                check(actual.size == 6 && actual[0] == i &&
                      actual[1] == j-i && actual[2] == k-j &&
                      actual[3] == m-k && actual[4] == p-m &&
                      actual[5] == total-p,
                      "Шість котлет: N=" + total:string +
                      ", B=" + boundary:string + ", ранг=" + enumerated:string);
              }
            }
          }
        }
      }
      check(tested.countAll() == enumerated,
            "Шість котлет: потужність N=" + total:string +
            ", B=" + boundary:string);
    }
  }
}

// Сім частин, два різні діапазони: [3,3] і [3,4].
// Для фіксованих частин лише сума 21 має один ранг.
// Для [3,4] число рангів для N=21..28 дорівнює C(7,N-21):
// 1,7,21,35,35,21,7,1. Перевіряємо також N=20 та 7*upper+1.
// Незалежний повний лексикографічний перебір; 129 рангів,
// 13 перевірок потужності, 142 твердження; очікувано 7258 загалом.
// Дослідження, не історичний свідок і не приймання Stage 6.
proc probeSevenSlotNarrowBoundedCompositions() {
  for upper in 3..4 {
    for total in 20..(7*upper+1) {
      var tested: BoundedCompositionCounter;
      tested.totalValue = total;
      tested.slotsTotal = 7;
      tested.lo = 3;
      tested.hi = upper;
      var enumerated = 0;
      for a in 3..upper {
        for b in 3..upper {
          for c in 3..upper {
            for d in 3..upper {
              for e in 3..upper {
                for f in 3..upper {
                  for g in 3..upper {
                    if a+b+c+d+e+f+g != total then continue;
                    enumerated += 1;
                    const actual = tested.unrank1(new bigint(enumerated));
                    check(actual.size == 7 && actual[0] == a &&
                          actual[1] == b && actual[2] == c &&
                          actual[3] == d && actual[4] == e &&
                          actual[5] == f && actual[6] == g,
                          "Сім частин: верхня межа=" + upper:string +
                          ", сума=" + total:string + ", ранг=" + enumerated:string);
                  }
                }
              }
            }
          }
        }
      }
      check(tested.countAll() == enumerated,
            "Сім частин: потужність, верхня межа=" + upper:string +
            ", сума=" + total:string);
    }
  }
}

// Сім додатних частин: N=6..11, B=-1 або кожна внутрішня межа.
// Незалежний оракул: бітові маски шести роздільників серед N-1
// позицій, від найбільшої маски до найменшої (лексикографічний порядок).
// Зовнішній прямий перебір додатних кортежів підтвердив усі списки.
// C(N-1,6) без межі, C(N-2,5) із межею; нуль при N<7.
// 51 родина, 2310 рангів, 2361 твердження; очікувано 9619 загалом.
// Лише дослідження, не історичний свідок і не приймання Stage 6.
proc probeSevenCutletPartitions() {
  for total in 6..11 {
    const limit = 2 ** (total-1);
    for boundary in -1..(total-1) {
      if boundary == 0 then continue;
      var tested: CutletPartitionCounter;
      tested.totalGaps = total;
      tested.slotsTotal = 7;
      tested.requiredBoundary = boundary;
      var enumerated = 0;
      for code in 0..(limit-1) {
        const mask = limit-1-code;
        var dividers = new list(int);
        var hit = boundary < 0;
        for pos in 1..(total-1) {
          if (mask / (2 ** (total-1-pos))) % 2 == 1 {
            dividers.pushBack(pos);
            if pos == boundary then hit = true;
          }
        }
        if dividers.size != 6 || !hit then continue;
        enumerated += 1;
        const actual = tested.unrank1(new bigint(enumerated));
        var equal = actual.size == 7;
        if equal {
          var previous = 0;
          for i in 0..5 {
            if actual[i] != dividers[i]-previous then equal = false;
            previous = dividers[i];
          }
          if actual[6] != total-previous then equal = false;
        }
        check(equal, "Сім котлет: N=" + total:string +
              ", B=" + boundary:string + ", ранг=" + enumerated:string);
      }
      check(tested.countAll() == enumerated,
            "Сім котлет: потужність N=" + total:string +
            ", B=" + boundary:string);
    }
  }
}

// П'ять частин у [17,19] та [18,20], зі спільним лічильником.
// Межі змінюються при кожній сумі 84..101, включно з порожніми
// родинами. Повний лексикографічний оракул: цифри числа в основі 3,
// не рекурсія DP. Коефіцієнти (1+x+x^2)^5 для зміщених сум:
// 1,5,15,30,45,51,45,30,15,5,1.
// 486 рангів + 36 потужностей = 522 твердження; разом 10141.
// Збереження одного кешу між конфігураціями перевіряє ізоляцію ключів.
// Дослідження, не історичний свідок і не приймання Stage 6.
proc probeShiftedBoundedCache() {
  var tested: BoundedCompositionCounter;
  tested.slotsTotal = 5;
  for total in 84..101 {
    for lower in 17..18 {
      tested.totalValue = total;
      tested.lo = lower;
      tested.hi = lower+2;
      var enumerated = 0;
      for code in 0..242 {
        var digits: [0..4] int;
        var rest = code;
        for p in 0..4 {
          digits[4-p] = lower + rest%3;
          rest /= 3;
        }
        if (+ reduce digits) != total then continue;
        enumerated += 1;
        const actual = tested.unrank1(new bigint(enumerated));
        var equal = actual.size == 5;
        if equal {
          for p in 0..4 do
            if actual[p] != digits[p] then equal = false;
        }
        check(equal, "Змінні межі: lo=" + lower:string +
              ", N=" + total:string + ", ранг=" + enumerated:string);
      }
      check(tested.countAll() == enumerated,
            "Змінні межі: незалежна потужність lo=" + lower:string +
            ", N=" + total:string);
    }
  }
}


// Переналаштовуємо той самий екземпляр CutletPartitionCounter за кількома параметрами.
// Еталон перебирає всі маски роздільників у спадному порядку, відбирає рівно
// slots-1 внутрішніх роздільників і потрібну межу, а тоді відновлює частини.
// Зберігаємо одну таблицю результатів протягом A->B->C->D->E->A. Кеш очищати заборонено.
proc probeCutletCacheCase(ref tested: CutletPartitionCounter,
                          total: int, slots: int, boundary: int,
                          expectedCount: int, caseName: string) {
  tested.totalGaps = total;
  tested.slotsTotal = slots;
  tested.requiredBoundary = boundary;

  const limit = 2 ** (total - 1);
  var enumerated = 0;
  for code in 0..(limit - 1) {
    const mask = limit - 1 - code;
    var dividers = new list(int);
    var hitBoundary = boundary < 0;
    for position in 1..(total - 1) {
      const bit = 2 ** (total - 1 - position);
      if (mask / bit) % 2 == 1 {
        dividers.pushBack(position);
        if position == boundary then hitBoundary = true;
      }
    }
    if dividers.size != slots - 1 || !hitBoundary then continue;

    enumerated += 1;
    const actual = tested.unrank1(new bigint(enumerated));
    var equal = actual.size == slots;
    if equal {
      var previousDivider = 0;
      for slotIndex in 0..(slots - 2) {
        if actual[slotIndex] != dividers[slotIndex] - previousDivider then
          equal = false;
        previousDivider = dividers[slotIndex];
      }
      if actual[slots - 1] != total - previousDivider then equal = false;
    }
    check(equal, "Переналаштування котлет: " + caseName +
          ", ранг=" + enumerated:string);
  }
  check(enumerated == expectedCount,
        "Переналаштування котлет: незалежна потужність " + caseName);
  check(tested.countAll() == enumerated,
        "Переналаштування котлет: DP-потужність " + caseName);
}

proc probeCutletCacheReconfiguration() {
  var tested: CutletPartitionCounter;
  probeCutletCacheCase(tested, 9, 4, -1, 56, "A 9/4/-1");
  probeCutletCacheCase(tested, 9, 4, 4, 21, "B 9/4/4");
  probeCutletCacheCase(tested, 9, 4, 2, 21, "C 9/4/2");
  probeCutletCacheCase(tested, 10, 4, 4, 28, "D 10/4/4");
  probeCutletCacheCase(tested, 9, 5, 4, 35, "E 9/5/4");
  probeCutletCacheCase(tested, 9, 4, -1, 56, "Відновлено A");
}

proc main() {
  writeln("DISCOVERY03_RESEARCH_ONLY=YES");
  probeCutletCompositions(7, 2);
  probeCutletCompositions(8, 3);
  probeCutletCompositions(9, -1);
  probeFourCutletPartitions();
  probeFiveCutletPartitions();
  probeSixCutletPartitions();
  probeSevenCutletPartitions();
  probeBoundedCompositions(12, 4, 8);
  probeFourSlotBoundedCompositions();
  probeFiveSlotBoundedCompositions();
  probeSixSlotBoundedCompositions();
  probeSevenSlotNarrowBoundedCompositions();
  probeShiftedBoundedCache();
  probeCutletCacheReconfiguration();
  probeWeaving();
  probeThreeMonthWeaving();
  probeUnequalThreeMonthWeaving();
  probeFourShortMonthWeavings();
  probeFourUnequalMonthWeavings();
  probeFourBridgeMonthWeavings();
  probeFourInnerMonthWeavings();
  probeFourExpandedMonthWeavings();
  probeFiveShortMonthWeavings();
  probeFiveUnequalMonthWeavings();
  probeFiveMiddleUnequalMonthWeavings();
  probeFiveInnerUnequalMonthWeavings();
  probeHistoricalControls();
  writeln("DISCOVERY03_PROBE_CHECKS=", checks);
  writeln("DISCOVERY03_PROBE_FAILURES=", failures);
  if failures != 0 then halt("Дослідний еталон виявив розбіжність. Для підтвердження очікуваної помилки потрібна перевірка.");
  writeln("DISCOVERY03_PROBE_RESULT=NO_WITNESS_IN_TESTED_FAMILIES");
}
