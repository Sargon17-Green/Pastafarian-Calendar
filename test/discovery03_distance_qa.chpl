// Ізольоване дослідження, не реалізація етапу 6.
use BigInteger;
use ExactMath only FOUNDATION_DAY, M;
use MonsterBootstrap;
use LegacyDayTag;
use Patch02Adapter;

var cases = 0;
var rawDiff = 0;
var inclusiveDiff = 0;

proc qaCheck(ok: bool, description: string) {
  if !ok then halt("DISCOVERY03_QA_FAIL: " + description);
}

proc verifyRoute(const ref ctx: MonsterContext, const ref day: bigint) {
  qaCheck(ctx.status == MonsterStatus.patch02Only &&
          ctx.phase == MonsterPhase.stoppedAtPatch02Boundary,
          "межа Patch02");
  qaCheck(ctx.discovery02Input == day &&
          ctx.discovery02LegacyOutput == oldDayTag(day) &&
          ctx.patch02CorrectedOutput == applyPatch02(oldDayTag(day), day),
          "справжній маршрут Patch02");
  qaCheck(ctx.branchTrace.size == 5 &&
          ctx.branchTrace[0] == "BOOTSTRAP_DISPATCH" &&
          ctx.branchTrace[1] == "DISCOVERY_01_OLD_REMAINDER" &&
          ctx.branchTrace[2] == "PATCH_01_LIFT_ZERO" &&
          ctx.branchTrace[3] == "DISCOVERY_02_OLD_DAY_TAG" &&
          ctx.branchTrace[4] == "PATCH_02_RESTORE_ODD_DAY_TAG",
          "слід без майбутньої фази");
  qaCheck(ctx.metrics.get("bootstrap.calls", 0) == 1 &&
          ctx.metrics.get("discovery01.calls", 0) == 1 &&
          ctx.metrics.get("patch01.calls", 0) == 1 &&
          ctx.metrics.get("discovery02.calls", 0) == 1 &&
          ctx.metrics.get("patch02.calls", 0) == 1 &&
          ctx.metrics.size == 5, "ізоляція метрик");
}

proc measure(const ref c: bigint, const ref t: bigint,
             const ref expectedOld: bigint, const ref expectedRaw: bigint) {
  const left = makePatch02Context(c, t, c);
  const right = makePatch02Context(c, t, t);
  verifyRoute(left, c);
  verifyRoute(right, t);
  const old = if left.patch02CorrectedOutput >= right.patch02CorrectedOutput
              then left.patch02CorrectedOutput - right.patch02CorrectedOutput
              else right.patch02CorrectedOutput - left.patch02CorrectedOutput;
  // Еталон хронології не читає теги, адаптери чи контекст.
  const raw = if c <= t then t - c else c - t;
  const inclusive = raw + 1;
  qaCheck(old == expectedOld && raw == expectedRaw, "фіксовані очікування");
  cases += 1;
  if old != raw then rawDiff += 1;
  if old != inclusive then inclusiveDiff += 1;
  writeln("CASE|", c, "|", t, "|", old, "|", raw, "|", inclusive);
}

proc pair(const ref c: bigint, const ref t: bigint,
          const ref expectedOld: bigint, const ref expectedRaw: bigint) {
  measure(c, t, expectedOld, expectedRaw);
  measure(t, c, expectedOld, expectedRaw);
}

proc small(c: int, t: int, old: int, raw: int) {
  pair(FOUNDATION_DAY + c, FOUNDATION_DAY + t,
       new bigint(old), new bigint(raw));
}

proc main() {
  const f = FOUNDATION_DAY;
  const bootstrap = makeBootstrapContext(f, f);
  const discovery01 = makeDiscovery01Context(f, f, M);
  const patch01 = makePatch01Context(f, f, M);
  const discovery02 = makeDiscovery02Context(f, f, f);
  small(-1, 0, 1, 1);
  small(-1, 1, 1, 2);
  small(0, 2, 4, 2);
  small(-2, 0, 3, 2);
  small(0, 1, 2, 1);
  small(0, 0, 0, 0);
  for exponent in [257, 300, 521] {
    const n = new bigint(1) << exponent;
    pair(f-n, f+n, new bigint(1), 2*n);
    pair(f-n, f-n+1, new bigint(2), new bigint(1));
    pair(f+n, f+n+1, new bigint(2), new bigint(1));
    pair(f-n, f-n, new bigint(0), new bigint(0));
    pair(f+n, f+n, new bigint(0), new bigint(0));
  }
  qaCheck(bootstrap.status == MonsterStatus.bootstrapOnly &&
          bootstrap.branchTrace.size == 1 &&
          discovery01.status == MonsterStatus.discoveryOnly &&
          discovery01.discovery01LegacyOutput == 0 &&
          discovery01.branchTrace.size == 2 &&
          patch01.status == MonsterStatus.patch01Only &&
          patch01.patch01CorrectedOutput == M &&
          patch01.branchTrace.size == 3 &&
          discovery02.status == MonsterStatus.discovery02Only &&
          discovery02.discovery02LegacyOutput == 0 &&
          discovery02.branchTrace.size == 4 &&
          !bootstrap.metrics.contains("patch02.calls") &&
          !discovery01.metrics.contains("patch02.calls") &&
          !patch01.metrics.contains("patch02.calls") &&
          !discovery02.metrics.contains("patch02.calls"), "попередні шляхи");
  qaCheck(cases == 42 && rawDiff == 26 && inclusiveDiff == 26,
          "точні лічильники");
  writeln("DISCOVERY03_DISTANCE_QA=PASS_RESEARCH_ONLY");
}
