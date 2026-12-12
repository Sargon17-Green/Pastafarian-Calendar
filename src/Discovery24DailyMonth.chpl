module Discovery24DailyMonth {
  use BigInteger;
  use List;
  use ExactMath only M, regularMod, save;
  use Discovery20OriginalTarget only StructureRequest;
  use Patch20FirstDaySauce only structureWithScar;
  use Patch23VirtualLengths only chooseLengths;
  use Discovery14LegacyWideSelector only discovery14Ask;

  record DailyReceipt {
    var lengths: list(int);
    var first: bigint;
    var step: int;
    var word: list(int);
  }

  // Старий спосіб підтримує залишки місяців, проте не стежить за
  // порядком їх відкриття й закриття та не обирає ціле слово за рангом.
  proc legacyChooseEachDaySeparately(const ref lengths: list(int), const ref first: bigint,
                                    step: int): list(int) {
    const m = lengths.size;
    if m < 1 || m > 47 || first < 1 || first > M || (step != 1 && step != -1) then
      halt("Помилковий поденний запит.");
    var remaining = lengths;
    var days = 0;
    for x in lengths {
      if x < 1 || x > 123 then halt("Довжина місяця поза межами.");
      days += x;
    }
    var word = new list(int);
    var answer = first;
    for t in 1..days {
      var slot = regularMod(answer-1,m):int;
      var skipped = 0;
      while remaining[slot] == 0 {
        slot = (slot+1)%m;
        skipped += 1;
        if skipped >= m then halt("Не залишилось вільного місяця.");
      }
      word.pushBack(slot+1);
      remaining[slot] -= 1;
      answer = save(answer+step);
    }
    return word;
  }

  proc discoverWeaving(const ref req: StructureRequest): DailyReceipt {
    const picked = chooseLengths(req);
    const state = structureWithScar(req);
    const stream = discovery14Ask(state.authoritative,4,new bigint(32));
    const word = legacyChooseEachDaySeparately(picked.lengths,stream.first,stream.step);
    return new DailyReceipt(picked.lengths,stream.first,stream.step,word);
  }
}
