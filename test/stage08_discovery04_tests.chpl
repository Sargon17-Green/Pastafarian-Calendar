use BigInteger;
use ExactMath only FOUNDATION_DAY, save, square;
use LegacyStoneMutation;
use MonsterBootstrap;
use NormativeOracle only buildStones, Stone;

var checks = 0;
var failures = 0;

proc check(condition: bool, description: string) {
  checks += 1;
  if condition then
    writeln("ГАРАЗД: ", description);
  else {
    failures += 1;
    writeln("ПОМИЛКА: ", description);
  }
}

proc sameState(const ref left: StoneState,
               const ref right: StoneState): bool {
  return left.wheat == right.wheat &&
         left.barley == right.barley &&
         left.salt == right.salt &&
         left.bitter == right.bitter &&
         left.red == right.red;
}

proc snapshotStep(i: int, const ref old: StoneState): StoneState {
  var next: StoneState;
  // Test-only oracle: all five right-hand sides read exclusively from old.
  next.wheat = save(square(old.wheat) + 3 * old.barley + i);
  next.barley = save(square(old.barley) + 5 * old.salt + old.wheat);
  next.salt = save(square(old.salt) + 7 * old.bitter + old.barley);
  next.bitter = save(square(old.bitter) + 11 * old.red + old.salt);
  next.red = save(square(old.red) + 13 * old.wheat + old.bitter);
  return next;
}

proc fromReference(const ref stone: Stone): StoneState {
  return new StoneState(stone.wheat, stone.barley, stone.salt,
                        stone.bitter, stone.red);
}

proc differingFields(const ref actual: StoneState,
                     const ref expected: StoneState): int {
  var count = 0;
  if actual.wheat != expected.wheat then count += 1;
  if actual.barley != expected.barley then count += 1;
  if actual.salt != expected.salt then count += 1;
  if actual.bitter != expected.bitter then count += 1;
  if actual.red != expected.red then count += 1;
  return count;
}

proc seedStone(): StoneState {
  return new StoneState(new bigint(17), new bigint(29), new bigint(43),
                        new bigint(71), new bigint(101));
}

proc testFirstTransition() {
  const seed = seedStone();
  const expected = snapshotStep(2, seed);
  const reference = buildStones();
  const oracleRow = fromReference(reference[2]);

  var direct = seed;
  const returned = mutateStonesWrong(2, direct);

  check(sameState(seed, seedStone()),
        "the original row-one snapshot remains unchanged");
  check(sameState(direct, returned),
        "mutateStonesWrong mutates in-place and returns the mutated state");
  check(sameState(expected, oracleRow),
        "the independent snapshot formula agrees with the test-only normative oracle");
  check(expected.wheat == 378 && expected.barley == 1073 &&
        expected.salt == 2375 && expected.bitter == 6195 &&
        expected.red == 10493,
        "the first snapshot row has the canonical five values");
  check(direct.wheat == 378 && direct.barley == 1434 &&
        direct.salt == 3780 && direct.bitter == 9932 &&
        direct.red == 25047,
        "the first legacy row has the canonical sequential values");
  check(direct.wheat == expected.wheat &&
        direct.barley != expected.barley &&
        direct.salt != expected.salt &&
        direct.bitter != expected.bitter &&
        direct.red != expected.red &&
        differingFields(direct, expected) == 4,
        "the first transition diverges in exactly four of five fields");
}

proc testRouteIsolation() {
  const f = FOUNDATION_DAY;
  const before = makePatch03Context(f, f + 1);
  const after = makeDiscovery04Context(f, f + 1);
  const reference = buildStones();

  check(before.status == MonsterStatus.patch03Only &&
        before.phase == MonsterPhase.stoppedAtPatch03Boundary,
        "Stage 7 Patch 03 predecessor is accepted");
  check(after.status == MonsterStatus.discovery04Only &&
        after.phase == MonsterPhase.stoppedAtDiscovery04Boundary,
        "Stage 8 route stops at the Discovery 04 boundary");
  check(after.discovery03LegacyOutput == before.discovery03LegacyOutput &&
        after.patch03CorrectedOutput == before.patch03CorrectedOutput,
        "Stage 6 legacy and Stage 7 corrected outputs remain unchanged");
  check(after.discovery04StoneTable[1].wheat == reference[1].wheat &&
        after.discovery04StoneTable[1].barley == reference[1].barley &&
        after.discovery04StoneTable[1].salt == reference[1].salt &&
        after.discovery04StoneTable[1].bitter == reference[1].bitter &&
        after.discovery04StoneTable[1].red == reference[1].red,
        "the legacy builder preserves the canonical initial row");
  check(after.discovery04StoneTable[2].wheat == 378 &&
        after.discovery04StoneTable[2].barley == 1434 &&
        after.discovery04StoneTable[2].salt == 3780 &&
        after.discovery04StoneTable[2].bitter == 9932 &&
        after.discovery04StoneTable[2].red == 25047,
        "the real route exposes the sequentially contaminated second row");
  check(before.branchTrace.size == 7 && after.branchTrace.size == 8 &&
        after.branchTrace[7] == "DISCOVERY_04_MUTATE_STONES_IN_PLACE",
        "the previous trace is extended by one Stage 8 event");
  if before.branchTrace.size == 7 && after.branchTrace.size == 8 {
    for i in 0..6 do
      check(after.branchTrace[i] == before.branchTrace[i],
            "the historical trace prefix is preserved");
  }
  check(before.metrics.size == 7 && after.metrics.size == 8 &&
        after.metrics.get("discovery04.calls", 0) == 1,
        "Stage 8 adds one observational metric");
  for key in ["bootstrap.calls", "discovery01.calls", "patch01.calls",
              "discovery02.calls", "patch02.calls", "discovery03.calls",
              "patch03.calls"] do
    check(before.metrics.get(key, 0) == 1 &&
          after.metrics.get(key, 0) == 1,
          "previous metric remains unchanged");
}

proc testFullStoneTable() {
  const f = FOUNDATION_DAY;
  const reference = buildStones();
  const ctx = makeDiscovery04Context(f, f + 1);
  var rows = 0;
  var divergentRows = 0;
  var divergentFields = 0;
  var firstRowDivergentFields = 0;

  for i in 1..46 {
    const actual = ctx.discovery04StoneTable[i];
    const expected = fromReference(reference[i]);
    const mismatches = differingFields(actual, expected);

    if mismatches > 0 then divergentRows += 1;
    divergentFields += mismatches;
    if i == 2 then firstRowDivergentFields = mismatches;
    rows += 1;
  }

  check(rows == 46, "the real legacy builder returns all 46 rows");
  check(firstRowDivergentFields == 4,
        "row 2 has exactly four sequential-mutation divergences");
  check(divergentRows > 0 && divergentFields >= 4,
        "the full legacy table diverges from the snapshot oracle");
  writeln("STAGE_08_COUNTS|rows=", rows,
          "|divergent_rows=", divergentRows,
          "|divergent_fields=", divergentFields,
          "|row2_divergent_fields=", firstRowDivergentFields);
}

proc main() {
  writeln("Stage 8 DISCOVERY04: sequential in-place stone mutation");
  testFirstTransition();
  testRouteIsolation();
  testFullStoneTable();

  if failures != 0 then
    halt("STAGE_08_DISCOVERY_04_GATE_FAILED: invariant failures=" + failures:string);

  writeln("STAGE_08_CHECKS=", checks);
  writeln("STAGE_08_DISCOVERY_04_EXPECTED_RED=CONFIRMED");
  halt("DISCOVERY04_EXPECTED_RED: sequential in-place mutation consumes updated fields instead of the frozen snapshot");
}
