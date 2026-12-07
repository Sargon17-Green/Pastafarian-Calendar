use BigInteger;
use ExactMath only M, FOUNDATION_DAY;
use Discovery14LegacyWideSelector;

proc main(args: [] string) {
  if args.size < 3 then halt("Expected mode and case number");
  const mode = args[1];
  const caseNumber = args[2]:int;
  if caseNumber < 1 || caseNumber > 6 then halt("Invalid case number");

  const offsetsC: [1..6] int = [0, 2, 12345, 0, 0, 0];
  const offsetsT: [1..6] int = [1, -3, 67890, 0, 550, 1006];
  const seal = new bigint(1);
  var ctx = makeDiscovery14Context(FOUNDATION_DAY + offsetsC[caseNumber],
                                   FOUNDATION_DAY + offsetsT[caseNumber]);

  if mode == "short" {
    if args.size != 3 then halt("Short mode accepts exactly one case number");
    const n = new bigint(10);
    for q in 1..6 {
      const stream = discovery14Ask(ctx, q, seal);
      const actual = discovery14Pick(ctx, stream, n);
      writeln("STAGE_28_SHORT|", caseNumber, "|", q, "|", stream.first, "|",
              stream.step, "|", actual.accepted, "|", actual.rejected, "|",
              actual.selected);
    }
    if ctx.shortDispatches != 6 || ctx.wideDispatches != 0 then
      halt("STAGE_28_UNEXPECTED_FAILURE short dispatch counters");
    writeln("STAGE_28_SHORT_CASE=PASS");
  } else if mode == "wide" {
    if args.size != 4 then halt("Wide mode requires a bowl number");
    const q = args[3]:int;
    if q < 1 || q > 6 then halt("Invalid bowl number");
    const stream = discovery14Ask(ctx, q, seal);
    const n = M + 1;
    writeln("STAGE_28_WIDE_ATTEMPT|", caseNumber, "|", q, "|",
            stream.first, "|", stream.step, "|", n);
    const actual = discovery14Pick(ctx, stream, n);
    writeln("STAGE_28_UNEXPECTED_WIDE_RETURN|", caseNumber, "|", q, "|",
            actual.selected);
  } else {
    halt("Unknown Stage28 probe mode");
  }
}
