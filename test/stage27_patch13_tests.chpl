use BigInteger;
use ExactMath only M, FOUNDATION_DAY;
use Patch12LatchedSuccessor;
use Discovery13BiasedSelector;
use Patch13UnbiasedSelector;

proc main() {
  const n = new bigint(10);
  const seal = new bigint(1);
  const limit = M - 7;
  const offsetsC: [1..6] int = [0, 2, 12345, 0, 0, 0];
  const offsetsT: [1..6] int = [1, -3, 67890, 0, 550, 1006];
  var natural = 0;
  var positive = 0;
  var negative = 0;
  var mismatch = 0;
  var controls = 0;
  var rejectedCases = 0;
  for caseNumber in 1..6 {
    const patched = makePatch12Context(FOUNDATION_DAY + offsetsC[caseNumber], FOUNDATION_DAY + offsetsT[caseNumber]);
    for q in 1..6 {
      const stream = discovery13Ask(patched, q, seal);
      const legacy = discovery13Pick(stream, n);
      const actual = patch13Pick(stream, n);
      if actual.accepted != stream.first || actual.rejected != 0 || actual.selected != legacy then halt("STAGE_27_UNEXPECTED_FAILURE природні випадки");
      if stream.step == 1 then positive += 1; else negative += 1;
      natural += 1;
      writeln("STAGE_27_NATURAL|", caseNumber, "|", q, "|", stream.first, "|", stream.step, "|", legacy, "|", actual.accepted, "|", actual.rejected, "|", actual.selected);
    }
  }
  for dir in 1..2 {
    const step = if dir == 1 then 1 else -1;
    for k in 0..7 {
      var stream: Discovery13Stream;
      stream.first = limit + k;
      stream.step = step;
      const legacy = discovery13Pick(stream, n);
      const actual = patch13Pick(stream, n);
      var expected = limit;
      var count = 0;
      if k > 0 {
        if step == 1 {
          expected = new bigint(1);
          count = 8-k;
        } else count = k;
      }
      const expectedId = if k > 0 && step == 1 then 1 else 10;
      if actual.accepted != expected || actual.rejected != count || actual.selected != expectedId then halt("STAGE_27_UNEXPECTED_FAILURE хвіст");
      if actual.rejected > 0 then rejectedCases += 1;
      if legacy != actual.selected then mismatch += 1; else controls += 1;
      writeln("STAGE_27_TAIL|", step, "|", k, "|", stream.first, "|", legacy, "|", actual.accepted, "|", actual.rejected, "|", actual.selected);
    }
  }
  // Додаткові точні граничні випадки N=1, N=M, N=M-1 і N=2 в обох напрямках.
  for domainIndex in 1..4 {
    var size = new bigint(1);
    if domainIndex == 2 then size = M;
    if domainIndex == 3 then size = M-1;
    if domainIndex == 4 then size = new bigint(2);
    for dir in 1..2 {
      var stream: Discovery13Stream;
      stream.first = M;
      stream.step = if dir == 1 then 1 else -1;
      const actual = patch13Pick(stream, size);
      writeln("STAGE_27_DOMAIN|", domainIndex, "|", stream.step, "|", size, "|", stream.first, "|", actual.accepted, "|", actual.rejected, "|", actual.selected);
    }
  }
  if natural != 36 || positive != 15 || negative != 21 || mismatch != 13 || controls != 3 || rejectedCases != 14 then halt("STAGE_27_UNEXPECTED_FAILURE охоплення");
  writeln("STAGE_27_PATCH13_GREEN=CONFIRMED");
}
