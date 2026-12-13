use BigInteger;
use ExactMath only FOUNDATION_DAY, save, square, wrap1;
use MonsterBootstrap;

var checks = 0;
var failures = 0;
proc check(condition: bool, description: string) {
  checks += 1;
  if !condition {
    failures += 1;
    writeln("FAIL: ", description);
  }
}

proc main() {
  const offsetsC: [1..6] int = [0, 2, 12345, 0, 0, 0];
  const offsetsT: [1..6] int = [1, -3, 67890, 0, 550, 1006];
  var requiredRed = 0;
  var otherRed = 0;
  var controls = 0;

  for caseNumber in 1..6 {
    const c = FOUNDATION_DAY + offsetsC[caseNumber];
    const t = FOUNDATION_DAY + offsetsT[caseNumber];
    const prior = makeDiscovery10Context(c, t);
    const actual = makePatch10Context(c, t);

    check(actual.status == MonsterStatus.patch10Only &&
          actual.phase == MonsterPhase.stoppedAtPatch10Boundary, "Межа Patch10");
    check(actual.patch07InputIndex == 1, "Перша фактична крапля");
    check(prior.branchTrace.size == 20 && actual.branchTrace.size == 21 &&
          actual.branchTrace[20] == "PATCH_10_SNAPSHOT_BOWL_UPDATE", "Трасування");
    check(actual.metrics.size == prior.metrics.size + 2 &&
          actual.metrics.get("patch10.calls", 0) == 1 &&
          actual.metrics.get("snapshotBowlUpdate.calls", 0) == 1, "Метрики");

    const stone = prior.patch04StoneTable[1];
    const factors: [1..6] bigint =
      [stone.wheat, stone.barley, stone.salt, stone.bitter, stone.red, stone.wheat];
    writeln("STAGE_21_INPUT|", caseNumber, "|", c, "|", t, "|",
            prior.patch08DropValue, "|", prior.patch08LegacyRank0);

    for pos in 1..6 {
      const id = prior.patch08Order[pos];
      const prevId = prior.patch08Order[wrap1(pos-1, 6)];
      const nextId = prior.patch08Order[wrap1(pos+1, 6)];
      const oldValue = prior.discovery09OldBowls[id];
      const s = oldValue + 2*prior.discovery09OldBowls[prevId] +
                3*prior.discovery09OldBowls[nextId] + prior.patch09Pours[pos] +
                prior.patch08DropValue + factors[pos];
      const expectedSnapshot = save(square(s) +
          5*prior.discovery09OldBowls[prevId]*prior.discovery09OldBowls[nextId] + pos);
      const patched = actual.patch10PatchedBowls[id];
      const discovery10Wrong = actual.discovery10WorkingBowls[id];

      check(actual.discovery09OldBowls[id] == prior.discovery09OldBowls[id] &&
            actual.patch08Order[pos] == id &&
            actual.patch09Pours[pos] == prior.patch09Pours[pos] &&
            actual.patch09BowlAlias[pos] == prior.patch09BowlAlias[pos] &&
            actual.discovery09Pours[pos] == prior.discovery09Pours[pos],
            "Збережено попередній контекст");
      check(discovery10Wrong == prior.discovery10WorkingBowls[id],
            "Збережено очікувану розбіжність Stage20");
      check(patched == expectedSnapshot, "Результат Patch10 за знімком");

      if pos >= 4 then check(actual.patch09Pours[pos] == 0, "Нульові доливання");
      if pos == 1 {
        if discovery10Wrong == expectedSnapshot then controls += 1;
      } else if pos == 2 || pos == 3 || pos == 6 {
        if discovery10Wrong != expectedSnapshot then requiredRed += 1;
      } else {
        if discovery10Wrong != expectedSnapshot then otherRed += 1;
      }

      writeln("STAGE_21_BOWL|", caseNumber, "|", pos, "|", id, "|",
              oldValue, "|", prior.patch09Pours[pos], "|", patched, "|",
              expectedSnapshot, "|", discovery10Wrong);
    }
  }

  check(controls == 6 && requiredRed == 18 && otherRed == 12,
        "Збережено охоплення очікуваних розбіжностей Stage20");
  if failures != 0 then halt("STAGE_21_UNEXPECTED_FAILURE");
  writeln("STAGE_21_CHECKS=", checks);
  writeln("STAGE_21_PATCH10_GREEN=CONFIRMED");
}
