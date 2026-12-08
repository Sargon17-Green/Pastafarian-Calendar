use BigInteger;
use ExactMath only M, FOUNDATION_DAY;
use Discovery13BiasedSelector;
use Discovery14LegacyWideSelector;
use Patch14WideSelector;

proc emit(kind: string, a: int, b: int, const ref n: bigint,
          const ref first: bigint, step: int, const ref r: Patch14Selection) {
  writeln("STAGE_29_ROW|", kind, "|", a, "|", b, "|", n, "|", first, "|",
          step, "|", r.places, "|", r.space, "|", r.wide0, "|", r.limit, "|",
          r.accepted, "|", r.rejected, "|", r.selected);
}

proc main() {
  const offsetsC: [1..6] int = [0, 2, 12345, 0, 0, 0];
  const offsetsT: [1..6] int = [1, -3, 67890, 0, 550, 1006];
  const seal = new bigint(1);
  const sizes: [1..3] bigint = [new bigint(10), M+1, M*M+1];
  for c in 1..6 {
    var ctx = makeDiscovery14Context(FOUNDATION_DAY + offsetsC[c],
                                     FOUNDATION_DAY + offsetsT[c]);
    for q in 1..6 {
      const stream = discovery14Ask(ctx, q, seal);
      for i in 1..3 {
        const r = patch14Pick(ctx, stream, sizes[i]);
        emit("natural", c, 3*(q-1)+i, sizes[i], stream.first, stream.step, r);
      }
    }
    if ctx.shortDispatches != 6 || ctx.wideDispatches != 12 then
      halt("Некоректні лічильники маршрутів");
  }
  const space = M*M;
  const ns: [1..2] bigint = [M+1, space/2+1];
  for i in 1..2 {
    const n = ns[i];
    const limit = (space/n)*n;
    const values: [1..5] bigint = [new bigint(1), limit-1, limit, limit+1, space];
    for j in 1..5 {
      for step in (-1, 1) {
        const r = acceptWideNumber(values[j], step, n, space);
        emit("edge", i, j, n, values[j], step, r);
      }
    }
  }
  writeln("STAGE_29_PATCH14_GREEN");
}
