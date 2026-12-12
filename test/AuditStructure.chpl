module AuditStructure {
  use BigInteger;
  use List;
  use ExactMath only FOUNDATION_DAY, fallingFactorialBig;
  use Discovery13BiasedSelector only Discovery13Stream;
  use Discovery16LegacyYearMaximum only Discovery16YearCandidate;
  use Discovery17LegacyAnchorTie only askDiscovery17;
  use Patch17AnchorTie only makePatch17Context, dispatchPatch17;
  use Patch18YearWalk only HistoricalYear, HistoricalGateLedger, anchorYear5000Patched;
  use Discovery19YearNumberCache only YearCachePayload;
  use Discovery20OriginalTarget only StructureRequest;
  use Patch20FirstDaySauce only structureWithScar;
  use Patch21GatePartition only legalSize, legalAt;
  use Discovery22RepeatedNames only chooseMonthAmount;
  use Patch22DistinctNames only namesAt;
  use Patch23VirtualLengths only VirtualLegacyList;
  use Patch24LegalWeaving only repairWeaving;
  use Discovery25ContiguousDay only WovenCalendar;
  use Patch25OccurrenceDay only occurrenceDay;
  use NormativeOracle only GateOracle, Year, YearCandidate, sauce, chooseMonthCount,
                           chooseCutletCount, CutletPartitionCounter, unrankDistinctNameIndices,
                           BoundedCompositionCounter, WeavingCounter, AnswerStream, chooseRank;

  private proc sameList(const ref a: list(int), const ref b: list(int)) throws {
    if a.size != b.size then throw new owned Error("Різні розміри послідовностей.");
    for j in 0..<a.size do if a[j] != b[j] then
      throw new owned Error("Вміст або порядок не збігається з еталоном.");
  }

  // Синтетичні межі перевіряють справжні фільтри й виправлення однакових довжин.
  private proc yearEdges() throws {
    const c = FOUNDATION_DAY;
    var raw = new list(Discovery16YearCandidate);
    for n in 5778..5781 do
      raw.pushBack(new Discovery16YearCandidate(-1,6,c-1,c-1+n));
    raw.pushBack(new Discovery16YearCandidate(-1,5,c-1,c+251));
    raw.pushBack(new Discovery16YearCandidate(-6,0,c-252,c));
    raw.pushBack(new Discovery16YearCandidate(-1,5,c-1,c+250));
    raw.pushBack(new Discovery16YearCandidate(-1,4,c-1,c+251));
    raw.pushBack(new Discovery16YearCandidate(0,6,c,c+252));
    for pos in 1..3 {
      var ctx = makePatch17Context(c);
      const stream = new Discovery13Stream(new bigint(pos),1);
      const got = dispatchPatch17(ctx,stream,raw);
      if got.rawCandidateCount != 9 || got.candidateCount != 3 ||
         got.discardedCandidateCount != 6 || got.orderedCandidates.size != 3 ||
         got.rank != pos || ctx.tieRuns != 1 || ctx.movedPairs != 1 then
        throw new owned Error("Помилковий відбір допустимих років.");
      const wanted = if pos == 3 then 5778 else 252;
      const opening = if pos == 1 then c-252 else c-1;
      if got.selected.openDay != opening || got.selected.closeDay != opening+wanted ||
         got.selected.closeIndex-got.selected.openIndex != (if pos == 3 then 7 else 6) then
        throw new owned Error("Не підтверджено межі тривалості або порядок однакових років.");
    }
  }

  private proc anchorFamily() throws {
    const c = FOUNDATION_DAY;
    var actual: HistoricalGateLedger;
    var oracle: GateOracle;
    const year = anchorYear5000Patched(actual,c);
    const standard = oracle.year5000(c);
    if year.number != 5000 || year.number != standard.number ||
       year.openGateIndex != standard.openGateIndex || year.closeGateIndex != standard.closeGateIndex ||
       year.openGateDay != standard.openGateDay || year.closeGateDay != standard.closeGateDay then
      throw new owned Error("Не збігається вибраний якір.");
    var raw = new list(Discovery16YearCandidate);
    for a in actual.low..actual.high {
      const left = actual.at(a);
      if left >= c then continue;
      for b in actual.low..actual.high {
        const right = actual.at(b);
        if right >= c then raw.pushBack(new Discovery16YearCandidate(a,b,left,right));
      }
    }
    var ctx = makePatch17Context(c);
    const stream = askDiscovery17(ctx.prior);
    const got = dispatchPatch17(ctx,stream,raw);
    // Незалежне перебирання за нормативними воротами з сортуванням вставками.
    var expected = new list(YearCandidate);
    const low = oracle.minKnownGateIndex;
    const high = oracle.maxKnownGateIndex;
    for a in low..<high {
      for b in (a+6)..high {
        if !oracle.validYearPair(a,b) then continue;
        const left = oracle.gateDay(a);
        const right = oracle.gateDay(b);
        if left >= c || right < c then continue;
        const pair = new YearCandidate(a,b,left,right);
        var pos = 0;
        while pos < expected.size {
          if oracle.candidateComesBefore(pair,expected[pos]) then break;
          pos += 1;
        }
        expected.insert(pos,pair);
      }
    }
    if expected.size == 0 || got.orderedCandidates.size != expected.size ||
       got.selected.openIndex != standard.openGateIndex ||
       got.selected.closeIndex != standard.closeGateIndex then
      throw new owned Error("Не збігається родина кандидатів року.");
    for j in 0..<expected.size {
      const a = got.orderedCandidates[j];
      const b = expected[j];
      if a.openIndex != b.openIndex || a.closeIndex != b.closeIndex ||
         a.openDay != b.openDay || a.closeDay != b.closeDay then
        throw new owned Error("Порушено точний склад або порядок кандидатів.");
    }
  }

  // Контрольовані інтервали задають обидва кінці діапазону вибору.
  // Потоки обчислюються з днів, без підміни значень чаш.
  private proc amounts(shift: int, length: int, gaps: int, cuts: int, months: int) throws {
    const c = FOUNDATION_DAY;
    const left = c-shift-1;
    const y = new HistoricalYear(new bigint(5000),-1,gaps-1,left,left+length);
    const req = new StructureRequest(new YearCachePayload(c,y),c,false);
    var state = structureWithScar(req);
    const standard = new Year(y.number,y.openGateIndex,y.closeGateIndex,left,left+length);
    const s = sauce(c,left+1);
    const n = state.choice.cutletCount;
    const m = chooseMonthAmount(state,length);
    if n != cuts || n != chooseCutletCount(s,standard) ||
       m != months || m != chooseMonthCount(s,standard) then
      throw new owned Error("Неправильна кількість котлет або місяців.");
  }

  private proc partitions(n: int, k: int, offset: int) throws {
    var control: CutletPartitionCounter;
    control.totalGaps = n;
    control.slotsTotal = k;
    control.requiredBoundary = offset;
    const size = legalSize(n,k,offset);
    if size < 1 || size != control.countAll() then
      throw new owned Error("Неправильна кількість розбиттів.");
    for probe in 1..3 {
      var pos = new bigint(1);
      if probe == 2 then pos = (size+1)/2;
      if probe == 3 then pos = size;
      const parts = legalAt(n,k,offset,pos);
      sameList(parts,control.unrank1(pos));
      var total = 0;
      var hit = offset == -1;
      for value in parts {
        if value < 1 then throw new owned Error("Виявлено порожню частину.");
        total += value;
        if total == offset then hit = true;
      }
      if total != n || parts.size != k || !hit then
        throw new owned Error("Порушено межі розбиття.");
    }
  }

  private proc distinct(n: int, k: int) throws {
    const size = fallingFactorialBig(n,k);
    for probe in 1..3 {
      var pos = new bigint(1);
      if probe == 2 then pos = (size+1)/2;
      if probe == 3 then pos = size;
      const got = namesAt(n,k,pos);
      sameList(got.names,unrankDistinctNameIndices(n,k,pos));
      var seen: [1..n] bool;
      var restored = new bigint(1);
      for j in 0..<k {
        const id = got.names[j];
        if id < 1 || id > n || seen[id] then throw new owned Error("Повторена назва.");
        var smaller = 0;
        for x in 1..<id do if !seen[x] then smaller += 1;
        restored += smaller*fallingFactorialBig(n-j-1,k-j-1);
        seen[id] = true;
      }
      if restored != pos then throw new owned Error("Не відтворено ранг назв.");
    }
  }

  private proc lengthsAtEdges(length: int, k: int) throws {
    var family: VirtualLegacyList;
    family.build(length,k);
    var control: BoundedCompositionCounter;
    control.totalValue = length;
    control.slotsTotal = k;
    control.lo = 4;
    control.hi = 123;
    const size = family.count();
    if size < 1 || size != control.countAll() then
      throw new owned Error("Не збігаються розміри родини довжин.");
    var hasMin = false, hasMax = false;
    for probe in 1..3 {
      var pos = new bigint(1);
      if probe == 2 then pos = (size+1)/2;
      if probe == 3 then pos = size;
      const parts = family.itemAt1(pos);
      sameList(parts,control.unrank1(pos));
      var total = 0;
      for x in parts {
        if x < 4 || x > 123 then throw new owned Error("Довжина поза межами.");
        if x == 4 then hasMin = true;
        if x == 123 then hasMax = true;
        total += x;
      }
      if parts.size != k || total != length then throw new owned Error("Порушено суму довжин.");
    }
    if !hasMax || (length == 252 && !hasMin) then
      throw new owned Error("Граничну довжину не досягнуто.");
  }

  private proc weaving(interleaved: bool) throws {
    var lengths = new list(int);
    for j in 1..3 do lengths.pushBack(4);
    var control: WeavingCounter;
    control.lengths = lengths;
    const size = control.countAll();
    const first = if interleaved then size else new bigint(1);
    const got = repairWeaving(lengths,first,1);
    const pos = chooseRank(new AnswerStream(first,1),size);
    if size != 1301 || got.familySize != size || got.chosenRank != pos ||
       got.word.size != 12 then throw new owned Error("Неправильний вибір плетіння.");
    sameList(got.word,control.unrank1(pos));
    const calendar = new WovenCalendar(FOUNDATION_DAY,got.word,lengths);
    var last, counts: [1..3] int;
    var separated = false;
    for i in 0..<got.word.size {
      const id = got.word[i];
      if counts[id] > 0 && last[id] < i-1 then separated = true;
      counts[id] += 1;
      last[id] = i;
      const receipt = occurrenceDay(calendar,FOUNDATION_DAY+i);
      if receipt.monthId != id || receipt.dayInMonth != counts[id] ||
         receipt.oldGuess != i+1 then throw new owned Error("Не збігається день місяця.");
    }
    if separated != interleaved then throw new owned Error("Не підтверджено вид плетіння.");
    for id in 1..3 do if counts[id] != 4 then throw new owned Error("Порушено кратність.");
  }

  proc auditStructure() throws {
    yearEdges();
    anchorFamily();
    amounts(44,252,6,6,3);
    amounts(63,252,6,6,47);
    amounts(2,5778,17,17,47);
    partitions(8,6,-1);
    partitions(8,6,4);
    partitions(20,17,10);
    distinct(17,6);
    distinct(17,17);
    distinct(47,3);
    distinct(47,47);
    lengthsAtEdges(252,4);
    lengthsAtEdges(5778,47);
    weaving(false);
    weaving(true);
    writeln("STRUCTURE|PASS");
  }
}
