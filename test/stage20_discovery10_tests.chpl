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
    const prior = makePatch09Context(c, t);
    const actual = makeDiscovery10Context(c, t);
    check(actual.status == MonsterStatus.discovery10Only &&
          actual.phase == MonsterPhase.stoppedAtDiscovery10Boundary, "Межа");
    check(actual.patch07InputIndex == 1, "Перша фактична крапля");
    check(prior.branchTrace.size == 19 && actual.branchTrace.size == 20 &&
          actual.branchTrace[19] == "DISCOVERY_10_IN_PLACE_BOWL_UPDATE", "Трасування");
    check(actual.metrics.size == prior.metrics.size + 2 &&
          actual.metrics.get("discovery10.calls", 0) == 1 &&
          actual.metrics.get("inPlaceBowlUpdate.calls", 0) == 1, "Метрики");
    const stone = prior.patch04StoneTable[1];
    const factors: [1..6] bigint =
      [stone.wheat, stone.barley, stone.salt, stone.bitter, stone.red, stone.wheat];
    writeln("STAGE_20_INPUT|", caseNumber, "|", c, "|", t, "|",
            prior.patch08DropValue, "|", prior.patch08LegacyRank0);
    for pos in 1..6 {
      const id = prior.patch08Order[pos];
      const prevId = prior.patch08Order[wrap1(pos-1, 6)];
      const nextId = prior.patch08Order[wrap1(pos+1, 6)];
      const s = prior.discovery09OldBowls[id] + 2*prior.discovery09OldBowls[prevId] +
                3*prior.discovery09OldBowls[nextId] + prior.patch09Pours[pos] +
                prior.patch08DropValue + factors[pos];
      const expected = save(square(s) + 5*prior.discovery09OldBowls[prevId]*
                            prior.discovery09OldBowls[nextId] + pos);
      const observed = actual.discovery10WorkingBowls[id];
      check(actual.discovery09OldBowls[id] == prior.discovery09OldBowls[id] &&
            actual.patch08Order[pos] == id &&
            actual.patch09Pours[pos] == prior.patch09Pours[pos] &&
            actual.patch09BowlAlias[pos] == prior.patch09BowlAlias[pos] &&
            actual.discovery09Pours[pos] == prior.discovery09Pours[pos], "Збережено попередній контекст");
      if pos >= 4 then check(actual.patch09Pours[pos] == 0, "Нульові доливання");
      if pos == 1 {
        check(observed == expected, "Контроль першої позиції");
        if observed == expected then controls += 1;
      } else if pos == 2 || pos == 3 || pos == 6 {
        check(observed != expected, "Обов’язкова розбіжність");
        if observed != expected then requiredRed += 1;
      } else {
        if observed != expected then otherRed += 1;
      }
      writeln("STAGE_20_BOWL|", caseNumber, "|", pos, "|", id, "|",
              prior.discovery09OldBowls[id], "|", prior.patch09Pours[pos], "|",
              observed, "|", expected);
    }
  }
  check(controls == 6 && requiredRed == 18 && otherRed == 12, "Охоплення");
  if failures != 0 then halt("STAGE_20_UNEXPECTED_FAILURE");
  writeln("STAGE_20_CHECKS=", checks);
  writeln("STAGE_20_DISCOVERY10_EXPECTED_RED=CONFIRMED");
  halt("STAGE_20_INTENTIONAL_EXPECTED_RED");
}
