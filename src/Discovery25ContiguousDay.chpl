module Discovery25ContiguousDay {
  use BigInteger;
  use List;
  use Discovery20OriginalTarget only StructureRequest;
  use Discovery24DailyMonth only discoverWeaving;
  use Patch24LegalWeaving only repairWeaving;

  record WovenCalendar {
    var yearFirstDay: bigint;
    var months: list(int);
    var lengths: list(int);
  }

  proc buildWovenCalendar(const ref req: StructureRequest): WovenCalendar {
    const daily = discoverWeaving(req);
    const result = repairWeaving(daily.lengths, daily.first, daily.step);
    return new WovenCalendar(req.payload.year.openGateDay + 1, result.word, daily.lengths);
  }

  // Історична оцінка з розділу 18 відлічує дні від початку року.
  proc oldContiguousMonthDayGuess(const ref structure: WovenCalendar, const ref tDay: bigint): bigint {
    if tDay < structure.yearFirstDay || tDay >= structure.yearFirstDay + structure.months.size then
      halt("Ціль поза плетінням року.");
    return tDay - structure.yearFirstDay + 1;
  }
}
