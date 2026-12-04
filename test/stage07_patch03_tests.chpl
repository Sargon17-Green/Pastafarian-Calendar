use BigInteger;
use ExactMath only FOUNDATION_DAY;
use MonsterBootstrap;

var cases = 0;
var failures = 0;
var divergences = 0;
var controls = 0;

proc check(condition: bool, description: string) {
  if !condition {
    failures += 1;
    writeln("ПОМИЛКА: ", description);
  }
}

proc testPair(const ref c: bigint, const ref t: bigint) {
  const old = makeDiscovery03Context(c, t);
  const ctx = makePatch03Context(c, t);
  var chronological = t - c;
  if chronological < 0 then chronological = -chronological;
  check(old.status == MonsterStatus.discovery03Only &&
        old.phase == MonsterPhase.stoppedAtDiscovery03Boundary &&
        !old.metrics.contains("patch03.calls"), "Ізоляція Discovery 03");
  check(ctx.status == MonsterStatus.patch03Only &&
        ctx.phase == MonsterPhase.stoppedAtPatch03Boundary, "Межа латки 03");
  check(ctx.calculationDay == c && ctx.targetDay == t &&
        ctx.discovery01Input == old.discovery01Input &&
        ctx.discovery01LegacyOutput == old.discovery01LegacyOutput &&
        ctx.patch01CorrectedOutput == old.patch01CorrectedOutput &&
        ctx.discovery02Input == old.discovery02Input &&
        ctx.discovery02LegacyOutput == old.discovery02LegacyOutput &&
        ctx.patch02CorrectedOutput == old.patch02CorrectedOutput &&
        ctx.discovery03CalculationTag == old.discovery03CalculationTag &&
        ctx.discovery03TargetTag == old.discovery03TargetTag &&
        ctx.discovery03LegacyOutput == old.discovery03LegacyOutput &&
        ctx.discovery03CalculationPatch02Verified &&
        ctx.discovery03TargetPatch02Verified, "Історичні сліди незмінні");
  check(old.branchTrace.size == 6 && ctx.branchTrace.size == 7,
        "Довжина трасування");
  if old.branchTrace.size == 6 && ctx.branchTrace.size == 7 {
    for i in 0..5 do check(ctx.branchTrace[i] == old.branchTrace[i],
                           "Незмінний префікс трасування");
    check(ctx.branchTrace[6] == "PATCH_03_CHRONOLOGICAL_DISTANCE", "Нова подія");
  }
  check(old.metrics.size == 6 && ctx.metrics.size == 7 &&
        ctx.metrics.get("patch03.calls", 0) == 1, "Окремий лічильник");
  for key in ["bootstrap.calls", "discovery01.calls", "patch01.calls",
              "discovery02.calls", "patch02.calls", "discovery03.calls"] do
    check(old.metrics.get(key, 0) == 1 && ctx.metrics.get(key, 0) == 1,
          "Незмінний лічильник попереднього етапу");
  check(ctx.patch03CorrectedOutput == chronological + 1, "Хронологічна відстань");
  if c == t then check(ctx.patch03CorrectedOutput == 1, "Той самий день");
  cases += 1;
  if old.discovery03LegacyOutput != chronological + 1 then divergences += 1;
  else controls += 1;
  writeln("CASE|", c, "|", t, "|", old.discovery03LegacyOutput, "|",
          ctx.patch03CorrectedOutput);
}

proc pairDays(const ref c: bigint, const ref t: bigint) {
  testPair(c, t);
  testPair(t, c);
}

proc main() {
  const f = FOUNDATION_DAY;
  pairDays(f - 1, f);
  pairDays(f - 1, f + 1);
  pairDays(f, f + 2);
  pairDays(f - 2, f);
  pairDays(f, f + 1);
  pairDays(f, f);

  for exponent in [257, 300, 521] {
    const n = new bigint(1) << exponent;
    pairDays(f - n, f + n);
    pairDays(f - n, f - n + 1);
    pairDays(f + n, f + n + 1);
    pairDays(f - n, f - n);
    pairDays(f + n, f + n);
  }


  if failures != 0 || cases != 42 || divergences != 26 || controls != 16 then
    halt("STAGE_07_PATCH_03_FAILED");
  writeln("STAGE_07_COUNTS|cases=", cases, "|divergences=", divergences, "|controls=", controls);
  writeln("STAGE_07_PATCH_03_RESULT=PASS");
}
