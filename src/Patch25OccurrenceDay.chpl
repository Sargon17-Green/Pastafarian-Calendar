module Patch25OccurrenceDay {
  use BigInteger;
  use Discovery25ContiguousDay only WovenCalendar, oldContiguousMonthDayGuess;

  record MonthDayReceipt {
    var oldGuess: bigint;
    var monthId: int;
    var dayInMonth: int;
  }

  // Стара оцінка ігнорує перемежування. Зберігаємо її, але номер дня
  // замінюємо кількістю входжень поточного місяця включно з ціллю.
  proc occurrenceDay(const ref structure: WovenCalendar, const ref tDay: bigint): MonthDayReceipt {
    const old = oldContiguousMonthDayGuess(structure,tDay);
    const at0 = (tDay-structure.yearFirstDay):int;
    const id = structure.months[at0];
    if id < 1 || id > structure.lengths.size then halt("Невідомий номер місяця.");
    var hits = 0;
    for j in 0..at0 do if structure.months[j] == id then hits += 1;
    if hits < 1 || hits > structure.lengths[id-1] then halt("День місяця поза межами.");
    return new MonthDayReceipt(old,id,hits);
  }
}
