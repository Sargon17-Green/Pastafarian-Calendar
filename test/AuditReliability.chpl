module AuditReliability {
  use BigInteger;
  use ExactMath only FOUNDATION_DAY;
  use SourceLanguageCatalog;
  use CalendarSpaghetti;

  proc emitDate(id: int, const ref c: bigint, const ref t: bigint, const ref d: FiveFields) {
    writeln("DATE|",id,"|",c,"|",t,"|",d.yearNumber,"|",d.cutletName,"|",d.dayInCutlet,
            "|",d.monthName,"|",d.dayInMonth);
  }

  proc equalDate(const ref a: FiveFields, const ref b: FiveFields): bool {
    return a.yearNumber == b.yearNumber && a.cutletName == b.cutletName &&
           a.dayInCutlet == b.dayInCutlet && a.monthName == b.monthName &&
           a.dayInMonth == b.dayInMonth;
  }

  proc rejectChange(ref manager: CalendarManager, const ref c: bigint, const ref t: bigint,
                    mode: int) throws {
    var options: CalendarControls;
    if mode == 1 then options.mainFailures = 3;
    if mode == 2 then options.sauceFailures = 3;
    if mode == 3 then options.damageCopy = true;
    const writes = manager.writes;
    const commits = manager.commits;
    const size = manager.structures.size;
    const prior = try! manager.structures["5000"];
    var refused = false;
    try {
      const discarded = manager.resolve(c,t,options);
    } catch e {
      const expected = if mode == 1 then "Вичерпано повтори обчислення дати."
        else if mode == 2 then "Вичерпано бюджет повторів соусу."
        else "Не збігається контрольна копія дати.";
      if e.message() != expected then halt("Несподіваний вид помилки.");
      refused = true;
    }
    if !refused || writes != manager.writes || commits != manager.commits ||
       size != manager.structures.size then halt("Після помилки лишилися незавершені зміни.");
    const ref after = try! manager.structures["5000"];
    if prior.guard.calculationDayFingerprint != after.guard.calculationDayFingerprint ||
       prior.woven.months.size != after.woven.months.size then halt("Замінено попередню структуру.");
    for j in prior.woven.months.indices do
      if prior.woven.months[j] != after.woven.months[j] then halt("Змінено плетіння після помилки.");
  }

  proc auditReliability() throws {
    const c = FOUNDATION_DAY;
    var plain: CalendarControls;
    var flags: CalendarControls;
    flags.logging = true;
    flags.compatibility = true;
    flags.mainFailures = 1;
    flags.sauceFailures = 1;
    var a,b: CalendarManager;
    b.metrics = new bigint(1) << 160;
    const isolated = calendarDateSpaghetti(c,c);
    const first = a.resolve(c,c,plain);
    if a.lastHit || !equalDate(first,isolated) || a.diagnostics.size != 0 then
      halt("Помилка початкового порівняння.");
    emitDate(1,c,c,first);
    const nextDay = new bigint(-15053458);
    const previousDay = new bigint(-15057703);
    const early = b.resolve(c,previousDay,flags);
    if b.mainRetries != 1 || b.sauceRetries != 1 || b.lastHit then halt("Немає першого повтору.");
    emitDate(2,c,previousDay,early);
    const late = a.resolve(c,nextDay,plain);
    emitDate(3,c,nextDay,late);
    const anotherLate = b.resolve(c,nextDay,flags);
    if !equalDate(late,anotherLate) then halt("Незалежні екземпляри не збігаються.");
    flags.mainFailures = 2;
    flags.sauceFailures = 2;
    const alternative = b.resolve(c,c,flags);
    if b.mainRetries != 2 || b.sauceRetries != 2 || b.diagnostics.size == 0 ||
       !equalDate(first,alternative) then halt("Зовнішні параметри змінили дату.");
    const anotherEarly = a.resolve(c,previousDay,plain);
    if !equalDate(anotherEarly,early) || a.writes != 3 || b.writes != 3 then
      halt("Не збігаються переставлені ключі.");
    for t in [c,previousDay,nextDay] {
      const left = a.resolve(c,t,plain);
      const right = b.resolve(c,t,flags);
      if !a.lastHit || !b.lastHit || !equalDate(left,right) then halt("Вплив порядку ключів.");
    }
    for mode in 1..3 {
      rejectChange(a,c+1,c,mode);
      const restored = a.resolve(c,c,plain);
      if !a.lastHit || !equalDate(first,restored) then halt("Не відновлено попередню дату.");
    }
    const changed = a.resolve(c+1,c-1,flags);
    if a.lastHit || changed.yearNumber != 5000 || a.writes != 4 then halt("Чужий день пройшов захист.");
    emitDate(4,c+1,c-1,changed);
    const changedBack = a.resolve(c,c,flags);
    if a.lastHit || !equalDate(first,changedBack) || a.writes != 5 then halt("Кеш змінив відповідь.");
    const opposite = b.resolve(c-1,c+1,plain);
    if b.lastHit then halt("Пропущено інший день розрахунку.");
    emitDate(5,c-1,c+1,opposite);
    const targets = [-15055672,-15055670,-15057702,-15053459,-15057704,-15047892];
    for (i,raw) in zip(6..11,targets) {
      const t = new bigint(raw);
      const date = a.resolve(c,t,plain);
      if !a.lastHit then halt("Загублено збережений ключ року.");
      emitDate(i,c,t,date);
    }
    writeln("RELIABILITY|PASS");
  }

  proc auditCatalog() throws {
    for j in CUTLET_DOMAIN do writeln("CUTLET|",j,"|",cutletNameByCanonicalIndex(j));
    for j in MONTH_DOMAIN do writeln("MONTH|",j,"|",monthNameByCanonicalIndex(j));
    const isolated = calendarDateSpaghetti(FOUNDATION_DAY,FOUNDATION_DAY);
    emitDate(99,FOUNDATION_DAY,FOUNDATION_DAY,isolated);
  }
}
