use BigInteger;
use ExactMath only M, FOUNDATION_DAY;
use Patch12LatchedSuccessor;
use Discovery13BiasedSelector;

proc main() {
  const n = new bigint(10);
  const seal = new bigint(1);
  const limit = M - 7;
  const offsetsC: [1..6] int = [0, 2, 12345, 0, 0, 0];
  const offsetsT: [1..6] int = [1, -3, 67890, 0, 550, 1006];
  var natural = 0;
  var negative = 0;
  var positive = 0;
  var mismatch = 0;
  var controls = 0;
  for caseNumber in 1..6 {
    const patched = makePatch12Context(FOUNDATION_DAY + offsetsC[caseNumber], FOUNDATION_DAY + offsetsT[caseNumber]);
    for q in 1..6 {
      const stream = discovery13Ask(patched, q, seal);
      const actual = discovery13Pick(stream, n);
      if stream.first < 1 || stream.first > limit || actual < 1 || actual > n then
        halt("STAGE_26_UNEXPECTED_FAILURE діапазон природних значень");
      if stream.step == 1 then positive += 1;
      else if stream.step == -1 then negative += 1;
      else halt("STAGE_26_UNEXPECTED_FAILURE напрямок");
      natural += 1;
      writeln("STAGE_26_NATURAL|", caseNumber, "|", q, "|", stream.first, "|", stream.step, "|", actual);
    }
  }
  for dir in 1..2 {
    const step = if dir == 1 then 1 else -1;
    for k in 0..7 {
      var stream: Discovery13Stream;
      stream.first = limit + k;
      stream.step = step;
      const actual = discovery13Pick(stream, n);
      // Лише для еталона. Обхід надлишкового хвоста доходить до 1 (+) або limit (-).
      var expected = n;
      if k > 0 && step == 1 then expected = new bigint(1);
      if actual != expected then mismatch += 1;
      else controls += 1;
      writeln("STAGE_26_TAIL|", step, "|", k, "|", stream.first, "|", actual, "|", expected);
    }
  }
  if natural != 36 || positive != 15 || negative != 21 || mismatch != 13 || controls != 3 then
    halt("STAGE_26_UNEXPECTED_FAILURE охоплення");
  writeln("STAGE_26_COVERAGE|natural=36/36|positive=15|negative=21|tail=16/16|mismatch=13/16|controls=3/16");
  writeln("STAGE_26_DISCOVERY13_EXPECTED_RED=CONFIRMED");
  halt("STAGE_26_EXPECTED_RED");
}
