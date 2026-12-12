module CalendarSpaghetti {
  use BigInteger;
  use Map;
  use List;
  use SourceLanguageCatalog only cutletNameByCanonicalIndex, monthNameByCanonicalIndex;
  use ExactMath only fallingFactorialBig;
  use Discovery14LegacyWideSelector only discovery14Ask;
  use Patch14WideSelector only patch14Pick;
  use Patch18YearWalk only HistoricalYear, HistoricalGateLedger;
  use Discovery19YearNumberCache only YearCachePayload;
  use Patch19GuardedYearCache only GuardedYearCacheEntry, makeGuardedEntry, sameGate;
  use Discovery20OriginalTarget only StructureRequest, chooseStructureCount;
  use Patch20FirstDaySauce only StructureDetour, structureWithScar;
  use Patch21GatePartition only interiorOffset, legalSize, legalAt;
  use Discovery22RepeatedNames only chooseMonthAmount;
  use Patch22DistinctNames only namesAt;
  use Patch23VirtualLengths only VirtualLegacyList;
  use Patch24LegalWeaving only repairWeaving;
  use Discovery25ContiguousDay only WovenCalendar;
  use Patch25OccurrenceDay only occurrenceDay;
  use Discovery26ClosedOpening only AnchoredRoute;
  use Patch26OpenClosedYear only walkOpenClosed;
  use SauceWithScars only sauceWithScars;

  record FiveFields {
    var yearNumber: bigint;
    var cutletName: string;
    var dayInCutlet: bigint;
    var monthName: string;
    var dayInMonth: int;
  }

  record CalendarControls {
    var logging: bool = false;
    var compatibility: bool = false;
    var retryBudget: int = 2;
    var mainFailures: int = 0;
    var sauceFailures: int = 0;
    var damageCopy: bool = false;
  }

  record CalendarStructure {
    var guard: GuardedYearCacheEntry;
    var partition: list(int);
    var cutletEnds: list(bigint);
    var cutletNames: list(int);
    var monthNames: list(int);
    var woven: WovenCalendar;
  }

  // Стан окремого виклику. На помилці звільняється і кандидат, і реєстр воріт.
  record CalendarTransaction {
    var route: AnchoredRoute;
    var current: HistoricalYear;
    var pending: CalendarStructure;
    var streams: map(int, bigint);
    var target: bigint;
    var jump: bigint;
    var stepCount: bigint;
    var requiredCut: int = -1;
    var chosenCutlet: int = -1;
    var chosenMonth: int = -1;
    var phase: int = 0;
    var status: string = "початок";
    var hit: bool = false;
    var validated: bool = false;
    var result: FiveFields;
  }

  proc requireNames(const ref ids: list(int), maximum: int) throws {
    var used: [1..maximum] bool;
    for id in ids {
      if id < 1 || id > maximum || used[id] then
        throw new owned Error("Пошкоджений або повторений індекс назви.");
      used[id] = true;
    }
  }

  proc guardMatches(const ref prior: GuardedYearCacheEntry,
                    const ref wanted: GuardedYearCacheEntry): bool {
    return prior.calculationDayFingerprint == wanted.calculationDayFingerprint &&
           sameGate(prior.openGate,wanted.openGate) && sameGate(prior.closeGate,wanted.closeGate) &&
           prior.value.year.number == wanted.value.year.number;
  }

  // Повторна перевірка даних не створює альтернативної відповіді.
  proc validateStructure(ref gates: HistoricalGateLedger, const ref y: HistoricalYear,
                         const ref data: CalendarStructure, mandatory: int) throws {
    const k = data.partition.size;
    const m = data.monthNames.size;
    if k < 6 || k > 17 || k != data.cutletNames.size || k != data.cutletEnds.size ||
       m < 3 || m > 47 || m != data.woven.lengths.size ||
       data.woven.yearFirstDay != y.openGateDay+1 ||
       data.woven.months.size != y.closeGateDay-y.openGateDay then
      throw new owned Error("Неузгоджені розміри структури.");
    requireNames(data.cutletNames,17);
    requireNames(data.monthNames,47);
    var cut = 0;
    var present = mandatory == -1;
    for j in 0..<k {
      const part = data.partition[j];
      if part < 1 then throw new owned Error("Порожня котлета.");
      cut += part;
      if cut == mandatory then present = true;
      if y.openGateIndex+cut > y.closeGateIndex ||
         gates.at(y.openGateIndex+cut) != data.cutletEnds[j] then
        throw new owned Error("Втрачено відповідність між котлетами й воротами.");
    }
    if !present || cut != y.closeGateIndex-y.openGateIndex then
      throw new owned Error("Немає обов’язкового розрізу або кінцевих воріт.");
    var seen: [1..m] int;
    var opened = 0, closed = 0;
    for id in data.woven.months {
      if id < 1 || id > m then throw new owned Error("Невідомий місяць у плетінні.");
      if seen[id] == 0 {
        opened += 1;
        if opened != id then throw new owned Error("Порушено порядок перших появ.");
      }
      seen[id] += 1;
      if seen[id] == data.woven.lengths[id-1] {
        closed += 1;
        if closed != id then throw new owned Error("Порушено порядок останніх появ.");
      }
    }
    for id in 1..m do
      if seen[id] != data.woven.lengths[id-1] || seen[id] < 4 || seen[id] > 123 then
        throw new owned Error("Кількість появ не відповідає довжині.");
    if closed != m || opened != m then throw new owned Error("Неповне плетіння.");
  }

  proc selectRank(ref state: StructureDetour, ref tx: CalendarTransaction,
                  bowl: int, seal: int, const ref size: bigint): bigint throws {
    const stream = discovery14Ask(state.authoritative,bowl,new bigint(seal));
    if tx.streams.contains(seal) then throw new owned Error("Дубль печатки.");
    tx.streams.add(seal,stream.first);
    const answer = patch14Pick(state.authoritative,stream,size);
    if answer.selected < 1 || answer.selected > size then
      throw new owned Error("Поза межами родини.");
    return answer.selected;
  }

  record CalendarManager {
    // Збережено ключ за номером. Повторне використання потребує всіх трьох сторожів.
    var structures: map(string, CalendarStructure);
    var diagnostics: list(string);
    var metrics: bigint;
    var commits: int = 0;
    var writes: int = 0;
    var lastHit: bool = false;
    var mainRetries: int = 0;
    var sauceRetries: int = 0;

    proc ref observe(phase: int, const ref status: string, enabled: bool) {
      metrics += 1;
      if enabled then diagnostics.pushBack(phase:string + " " + status);
    }

    proc ref resolve(const ref c: bigint, const ref t: bigint,
                     const ref controls: CalendarControls): FiveFields throws {
      if controls.mainFailures < 0 || controls.sauceFailures < 0 || controls.retryBudget < 0 then
        throw new owned Error("Від’ємний бюджет або число відмов.");
      var tx: CalendarTransaction;
      var state: StructureDetour;
      var key: string;
      var attempt = 0, localRetries = 0;
      tx.target = t;
      // Кожний перехід обирає лише наступний обробник поточного виклику.
      while true {
        observe(tx.phase,tx.status,controls.logging);
        select tx.phase {
          when 0 {
            tx.current = tx.route.beginRoute(c);
            tx.status = "якір";
            tx.phase = 10;
          }
          when 10 {
            const walk = walkOpenClosed(tx.route,tx.current,t);
            tx.current = walk.year;
            tx.jump = walk.jumpGuess;
            tx.stepCount = walk.nextCalls + walk.previousCalls;
            if !(tx.current.openGateDay < t && t <= tx.current.closeGateDay) then
              throw new owned Error("Ціль не належить року.");
            tx.status = "рік визначено";
            tx.phase = 20;
          }
          when 20 {
            const payload = new YearCachePayload(c,tx.current);
            key = tx.current.number:string;
            tx.pending.guard = makeGuardedEntry(payload);
            const request = new StructureRequest(payload,t,false);
            tx.requiredCut = interiorOffset(tx.route.gates,request);
            if structures.contains(key) {
              const ref prior = try! structures[key];
              if guardMatches(prior.guard,tx.pending.guard) {
                tx.pending = prior;
                tx.hit = true;
                tx.status = "підтверджене влучення";
              } else {
                tx.status = "відхилено чужу структуру";
              }
            } else {
              tx.status = "порожній ключ";
            }
            tx.phase = if tx.hit then 70 else 30;
          }
          when 30 {
            const req = new StructureRequest(tx.pending.guard.value,t,false);
            const first = tx.current.openGateDay + 1;
            // PATCH20 зберігає старий контекст і перевіряє дату для вибору.
            // Власний автомат виконує той самий розрахунок під захистом повторів.
            const copy = structureWithScar(req);
            state.authoritative = sauceWithScars(c,first,controls.retryBudget,
                                                controls.sauceFailures,localRetries);
            state.choice = chooseStructureCount(req,state.authoritative,first);
            if copy.ghostDay != t || copy.rebuilt != (t != first) ||
               copy.choice.sauceDay != first || copy.choice.cutletCount != state.choice.cutletCount ||
               copy.choice.first != state.choice.first || copy.choice.step != state.choice.step then
              throw new owned Error("Неузгоджені копії соусу.");
            for i in 1..6 do
              if copy.choice.bowls[i] != state.choice.bowls[i] ||
                 copy.choice.latch[i] != state.choice.latch[i] then
                throw new owned Error("Розбіжність чаш або порядку.");
            tx.streams.add(20,state.choice.first);
            tx.status = "соус першого дня";
            tx.phase = 40;
          }
          when 40 {
            const y = tx.current;
            const n = y.closeGateIndex - y.openGateIndex;
            const k = state.choice.cutletCount;
            const space = legalSize(n,k,tx.requiredCut);
            const position = selectRank(state,tx,2,21,space);
            tx.pending.partition = legalAt(n,k,tx.requiredCut,position);
            var edge = y.openGateIndex;
            for part in tx.pending.partition {
              edge += part;
              tx.pending.cutletEnds.pushBack(tx.route.gates.at(edge));
            }
            const nameRank = selectRank(state,tx,5,22,fallingFactorialBig(17,k));
            tx.pending.cutletNames = namesAt(17,k,nameRank).names;
            tx.status = "котлети й назви";
            tx.phase = 50;
          }
          when 50 {
            const length = (tx.current.closeGateDay-tx.current.openGateDay):int;
            const m = chooseMonthAmount(state,length);
            var family: VirtualLegacyList;
            family.build(length,m);
            const position = selectRank(state,tx,3,31,family.count());
            tx.pending.woven.yearFirstDay = tx.current.openGateDay+1;
            tx.pending.woven.lengths = family.itemAt1(position);
            if controls.compatibility {
              // Повторне читання віртуального списку без його матеріалізації.
              const check = family.itemAt1(position);
              for j in 0..<m do if check[j] != tx.pending.woven.lengths[j] then
                throw new owned Error("Нестале читання довжин.");
            }
            tx.status = "довжини місяців";
            tx.phase = 60;
          }
          when 60 {
            const stream = discovery14Ask(state.authoritative,4,new bigint(32));
            tx.streams.add(32,stream.first);
            const word = repairWeaving(tx.pending.woven.lengths,stream.first,stream.step);
            tx.pending.woven.months = word.word;
            const m = tx.pending.woven.lengths.size;
            const nameRank = selectRank(state,tx,5,33,fallingFactorialBig(47,m));
            tx.pending.monthNames = namesAt(47,m,nameRank).names;
            tx.status = "плетіння та назви";
            tx.phase = 70;
          }
          when 70 {
            validateStructure(tx.route.gates,tx.current,tx.pending,tx.requiredCut);
            tx.validated = true;
            tx.status = "структура перевірена";
            tx.phase = 80;
          }
          when 80 {
            var before = tx.current.openGateDay;
            for j in 0..<tx.pending.cutletEnds.size {
              const last = tx.pending.cutletEnds[j];
              if before < t && t <= last {
                tx.chosenCutlet = tx.pending.cutletNames[j];
                break;
              }
              before = last;
            }
            if tx.chosenCutlet < 1 then throw new owned Error("Не визначено котлету.");
            const day = occurrenceDay(tx.pending.woven,t);
            tx.chosenMonth = tx.pending.monthNames[day.monthId-1];
            // Лише локальний кандидат. Повтор відкидає його до присвоєння.
            const candidate = new FiveFields(tx.current.number,
              cutletNameByCanonicalIndex(tx.chosenCutlet),t-before,
              monthNameByCanonicalIndex(tx.chosenMonth),day.dayInMonth);
            var duplicate = 0;
            for j in (0..(t-tx.pending.woven.yearFirstDay):int) by -1 do
              if tx.pending.woven.months[j] == day.monthId then duplicate += 1;
            if controls.damageCopy then duplicate += 1;
            if duplicate != candidate.dayInMonth || candidate.dayInCutlet < 1 then
              throw new owned Error("Не збігається контрольна копія дати.");
            if attempt < controls.mainFailures {
              if attempt >= controls.retryBudget then
                throw new owned Error("Вичерпано повтори обчислення дати.");
              attempt += 1;
              tx.chosenCutlet = -1;
              tx.chosenMonth = -1;
              tx.status = "повтор від перевіреної структури";
              tx.phase = 80;
            } else {
              tx.result = candidate;
              tx.status = "п’ять полів перевірено";
              tx.phase = 90;
            }
          }
          when 90 {
            if !tx.validated then throw new owned Error("Немає підтвердження структури.");
            if !tx.hit {
              structures.addOrReplace(key,tx.pending);
              writes += 1;
            }
            lastHit = tx.hit;
            mainRetries = attempt;
            sauceRetries = localRetries;
            commits += 1;
            return tx.result;
          }
          otherwise do throw new owned Error("Невідомий стан обчислення дати.");
        }
      }
      throw new owned Error("Вихід поза автоматом.");
    }
  }

  proc calendarDateSpaghetti(const ref calculationDay: bigint,
                             const ref targetDay: bigint): FiveFields throws {
    var manager: CalendarManager;
    var controls: CalendarControls;
    return manager.resolve(calculationDay,targetDay,controls);
  }
}
