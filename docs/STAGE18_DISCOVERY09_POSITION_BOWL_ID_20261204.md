# Stage18 / DISCOVERY09 — POSITION_BOWL_ID

## Frozen plan and scope

The frozen 55-stage plan at commit 0c2bad7393f4d66b77f884520f8ab6f5025feedd, docs/CALENDAR_55_STAGES.csv row 18, defines Stage18 as DISCOVERY09_POSITION_BOWL_ID with expected evidence EXPECTED_RED_AND_LIVE_LEGACY_PATH. Row 19 is the paired PATCH09 stage. This discovery does not implement Stage19.

Stage17/PATCH08 is accepted on SHA 7e96f6132759b6390fdff67ac2bfdbeab9d212e9. Its production BowlOrderForDropValue API is used as the live order source. Stage18 adds only a test-only seeded adapter, probe, and independent oracle; production source, BigInt, NormativeOracle, and canonical-name files remain unchanged.

## Measurable contract

Input:
- A valid permutation of bowl identifiers 1..6, produced by the accepted Stage17 production function from a signed drop value.
- A queried bowl identifier in 1..6.

Correct position-to-ID semantics:
1. Find the one-based position p for which Order[p] = QueriedBowlId.
2. Return Order[Wrap1(p + 1, 6)].
3. Reject queried IDs 0 and 7 with ERangeError.

Seeded expected-RED mutation:
- Deliberately treats QueriedBowlId as though it were the one-based position.
- Returns Order[Wrap1(QueriedBowlId + 1, 6)].
- This is a test-only mutation, not a historical-defect claim.

## Independent oracle and live corpus

The Python oracle independently enumerates all 720 permutations with itertools.permutations and independently applies the signed drop mapping:

rank1 = ((dropValue - 1) mod 720) + 1

Nine quotient blocks are used: -3..3, +10^35, and -10^35, each with offsets 1..720. Stage17 production generates all 6,480 live orders; each order is queried with all six bowl identifiers, for 38,880 cases.

Expected exact classification:
- 32,400 SEEDED_RED.
- 6,480 SEEDED_MATCH.
- For each queried bowl ID: 5,400 RED and 1,080 MATCH.
- 4/4 invalid-ID boundary checks rejected.
- 0 unexpected outcomes.

The matches are expected: they occur when the queried bowl ID equals its one-based position in that permutation. They are not a failure of the seeded-red experiment.

## Gates

1. Static scope guard pins the accepted Stage17 production source and its probe/oracle; no production or normative source changes are allowed in this discovery.
2. Native build and run on Free Pascal 3.2.2 with range/overflow checks, 1 GiB virtual-memory cap, and finite timeouts.
3. Exact native TSV comparison against the independent Python permutation oracle for all 38,880 queries.
4. Expected Native exit 1 is accepted only with exact RED/MATCH counts, empty stderr, exact TSV verification, and all invalid boundaries rejected.
5. ZIP SHA-256, CRC, strict UTF-8, and internal manifest verification before Stage18 acceptance.

Stage18 remains NOT_ACCEPTED until the completed exact-SHA run, job, log, and artifact are reviewed.
