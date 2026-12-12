use BigInteger;
use ExactMath only FOUNDATION_DAY;
use CalendarSpaghetti;
use SauceWithScars;
import NormativeOracle;

proc emit(i: int, const ref t: bigint, const ref got: FiveFields, hit: bool) {
  writeln("DATE|",i,"|",FOUNDATION_DAY,"|",t,"|",got.yearNumber,"|",got.cutletName,
          "|",got.dayInCutlet,"|",got.monthName,"|",got.dayInMonth,"|",hit:int);
}

proc main() throws {
  const c = FOUNDATION_DAY;
  var manager: CalendarManager;
  var controls: CalendarControls;
  controls.logging = true;
  controls.compatibility = true;
  controls.mainFailures = 1;
  controls.sauceFailures = 2;
  const first = manager.resolve(c,c,controls);
  if manager.lastHit || manager.writes != 1 || manager.mainRetries != 1 ||
     manager.sauceRetries != 2 || manager.diagnostics.size == 0 then halt("Немає доказу повторів.");
  emit(1,c,first,false);
  var gates: NormativeOracle.GateOracle;
  const year = gates.findTargetYear(c,c);
  const oracle = NormativeOracle.sauce(c,year.openGateDay+1);
  const historical = sauceWithScars(c,year.openGateDay+1);
  for j in 1..6 do
    if historical.prior.scar.prior.patch11FinalBowls[j] != oracle.bowls[j] ||
       historical.prior.scar.prior.patch11OrderAt46Latch[j] != oracle.orderAtDrop46[j] then
      halt("Не збігаються чаші або порядок.");
  var baseline: NormativeOracle.YearStructure;
  baseline.cutletCount = NormativeOracle.chooseCutletCount(oracle,year);
  baseline.cutletPartition = NormativeOracle.chooseCutletPartition(gates,c,oracle,year,baseline.cutletCount);
  baseline.cutletNameIndices = NormativeOracle.chooseCutletNameIndices(oracle,baseline.cutletCount);
  baseline.cutlets = NormativeOracle.materializeCutlets(gates,year,baseline.cutletPartition,baseline.cutletNameIndices);
  baseline.monthCount = NormativeOracle.chooseMonthCount(oracle,year);
  baseline.monthNameIndices = NormativeOracle.chooseMonthNameIndices(oracle,baseline.monthCount);
  // Плетіння незалежно перевіряє зовнішня арифметична перевірка.
  const snapshot = try! manager.structures["5000"];
  baseline.monthWeaving = snapshot.woven.months;
  if year.number != first.yearNumber || snapshot.monthNames.size != baseline.monthCount ||
     snapshot.cutletNames.size != baseline.cutletCount then halt("Інша структура року.");
  for j in 0..<baseline.cutletCount do
    if snapshot.cutletNames[j] != baseline.cutletNameIndices[j] ||
       snapshot.partition[j] != baseline.cutletPartition[j] ||
       snapshot.cutletEnds[j] != baseline.cutlets[j].lastDay then halt("Невірна котлета.");
  for j in 0..<baseline.monthCount do
    if snapshot.monthNames[j] != baseline.monthNameIndices[j] then halt("Невірна назва місяця.");
  const targets = [-15055672,-15055670,-15057702,-15053459];
  controls = new CalendarControls();
  for (i,raw) in zip(2..5,targets) {
    const t = new bigint(raw);
    const got = manager.resolve(c,t,controls);
    const check = NormativeOracle.calendarDateFromStructure(year,baseline,t);
    if !manager.lastHit || manager.writes != 1 || got.yearNumber != check.yearNumber ||
       got.cutletName != check.cutletName || got.dayInCutlet != check.dayInCutlet ||
       got.monthName != check.monthName || got.dayInMonth != check.dayInMonth then
      halt("Розбіжність дати з кешу.");
    emit(i,t,got,true);
  }
  controls.sauceFailures = 3;
  var failed = false;
  try {
    const discarded = manager.resolve(c+1,c,controls);
  } catch {
    failed = true;
  }
  if !failed || manager.commits != 5 || manager.writes != 1 ||
     manager.structures.size != 1 || manager.structures["5000"].guard.calculationDayFingerprint != c then
    halt("Невдале обчислення змінило кеш.");
  const again = calendarDateSpaghetti(c,c);
  emit(6,c,again,false);
  writeln("STAGE_54_INTEGRATION_GREEN");
}
