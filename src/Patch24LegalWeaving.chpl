module Patch24LegalWeaving {
  use BigInteger;
  use List;
  use Discovery13BiasedSelector only Discovery13Stream;
  use Discovery14LegacyWideSelector only Discovery14Context;
  use Patch14WideSelector only patch14Pick;
  use Discovery21AllPartitions only combinationsExact;
  use Discovery24DailyMonth only legacyChooseEachDaySeparately;

  record WeavingReceipt {
    var familySize: bigint;
    var chosenRank: bigint;
    var usedOld: bool;
    var word: list(int);
    var ghost: list(int);
  }

  // G[j,n] рахує вставки ще не відкритих місяців від j у фіксований
  // залишок із n днів. Після першої появи j залишаємо p старих днів.
  // Остання поява йде після них. Решта k−2 місць утворюють комбінацію.
  private proc countInsertions(const ref lengths: list(int), ref g: [?D] bigint) {
    const m = lengths.size;
    var bound = 0;
    for k in lengths do bound += k-1;
    for t in 0..bound do g[m+1,t] = new bigint(1);
    for j in 1..m by -1 {
      const k = lengths[j-1];
      bound -= k-1;
      var total = new bigint(0);
      var ways = new bigint(1);
      for p in 0..bound {
        if p > 0 then ways = (ways * (p+k-2)) / p;
        total += ways*g[j+1,p+k-1];
        g[j,p] = total;
      }
    }
  }

  private proc selectWord(const ref lengths: list(int), const ref g: [?D] bigint,
                          const ref position: bigint): list(int) {
    const m = lengths.size;
    var remaining: [1..m] int;
    var unopened = 1;
    var days = 0;
    var base = new bigint(1);
    var cursor = position;
    var result = new list(int);
    while unopened <= m || days > 0 {
      if cursor < 1 || cursor > base*g[unopened,days] then halt("Помилка рангу плетіння.");
      var scale = new bigint(0);
      if days > 0 then scale = g[unopened,days-1];
      const active = base * scale;
      if cursor > active {
        // Новий номер більший за всі активні й утворює останній блок.
        if unopened > m then halt("Немає наступного місяця.");
        cursor -= active;
        const tail = lengths[unopened-1] - 1;
        base *= combinationsExact(days+tail-1,tail-1);
        remaining[unopened] = tail;
        days += tail;
        result.pushBack(unopened);
        unopened += 1;
      } else {
        // Для p днів у префіксі активних місяців останній із них
        // займає кінцеве місце. Частка слів із меншим першим номером
        // дорівнює (p-r)/(p-1). Ділення ціле для повного блоку.
        var high = base;
        var p = days;
        var taken = false;
        for i in 1..<unopened by -1 {
          const r = remaining[i];
          if r == 0 then continue;
          var low = new bigint(0);
          if p > 1 then low = (high*(p-r))/(p-1);
          const smaller = low*scale;
          if cursor > smaller {
            cursor -= smaller;
            base = high-low;
            remaining[i] -= 1;
            days -= 1;
            result.pushBack(i);
            taken = true;
            break;
          }
          high = low;
          p -= r;
        }
        if !taken then halt("Не знайдено допустимого місяця.");
      }
    }
    if base != 1 || cursor != 1 then halt("Некоректний кінцевий ранг.");
    return result;
  }

  proc repairWeaving(const ref lengths: list(int), const ref first: bigint,
                     step: int): WeavingReceipt {
    const m = lengths.size;
    var totalDays = 0;
    for k in lengths {
      if k < 4 || k > 123 then halt("Некоректна довжина місяця.");
      totalDays += k;
    }
    if m < 1 || m > 47 || totalDays > 5778 then halt("Некоректна родина плетіння.");
    // Поденний спосіб не гарантував порядку появ. Виконуємо його окремо
    // й дозволяємо повернення тільки після рівності цілого слова.
    const ghost = legacyChooseEachDaySeparately(lengths,first,step);
    var g: [1..m+1,0..totalDays-m] bigint;
    countInsertions(lengths,g);
    const size = g[1,0];
    var selector: Discovery14Context;
    const stream = new Discovery13Stream(first,step);
    const choice = patch14Pick(selector,stream,size);
    const correct = selectWord(lengths,g,choice.selected);
    if correct.size != totalDays || ghost.size != totalDays then halt("Неповне плетіння.");
    var equal = true;
    for j in 0..<totalDays do if ghost[j] != correct[j] then equal = false;
    if equal then return new WeavingReceipt(size,choice.selected,true,ghost,ghost);
    return new WeavingReceipt(size,choice.selected,false,correct,ghost);
  }
}
