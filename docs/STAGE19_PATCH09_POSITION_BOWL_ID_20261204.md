# Stage19 / PATCH09 — POSITION_BOWL_ID

## Frozen plan and boundary

The frozen 55-stage plan at commit 0c2bad7393f4d66b77f884520f8ab6f5025feedd, docs/CALENDAR_55_STAGES.csv row 19, defines PATCH09_POSITION_BOWL_ID with LEGACY_RETAINED_AND_FULL_REGRESSION_GREEN.

Stage18/DISCOVERY09 was accepted on SHA b7fc4a5e574bd501f13028f3b44ec821828a265d with a live Stage17 production order path and a test-only seeded position/ID confusion. This patch implements the correct production mapping and retains the Stage18 seeded adapter unchanged as an expected-RED regression. It does not implement Stage20.

## Production contract

API:
NextBowlInDrop46Order(const Order: TPastafariBowlOrder; QueriedBowlId: Integer): Integer

Input:
- Order is a permutation of bowl IDs 1..6.
- QueriedBowlId is an ID, not a one-based position, and must be in 1..6.

Output:
- Find the one-based position p where Order[p] = QueriedBowlId.
- Return Order[(p mod 6) + 1], wrapping position 6 to position 1.
- Reject query IDs 0 and 7 with ERangeError.
- If the queried ID is absent from the supplied order, raise an exception.

The production function searches by bowl ID; it never indexes the order directly with the queried ID.

## Exact acceptance corpus

The Native probe rechecks all 720 Stage17 ordinal outputs and 6,480 signed/large drop values. Each live production order is queried with all six bowl IDs, producing 38,880 production calls.

The independent Python oracle enumerates all 720 permutations with itertools.permutations and verifies:
- 720/720 ordinal outputs GREEN.
- 38,880/38,880 production next-bowl outputs GREEN.
- Stage18 seeded adapter preserved: 32,400 SEEDED_RED and 6,480 SEEDED_MATCH.
- Per bowl ID: 5,400 RED and 1,080 MATCH.
- 4/4 invalid query-ID checks rejected.
- 0 unexpected outcomes.

The Stage18 expected-RED regression is rerun on the PATCH09 SHA. Prior accepted-stage regression suites and exact-SHA Stage01/02/03 plus Canonical Names Lock checks remain required.

## Gates

1. Static scope guard: no changes to BigInt, NormativeOracle, canonical-name lock/catalog, Stage17 oracle/probe, or Stage18 seeded adapter/probe/oracle.
2. Native build/run on Free Pascal 3.2.2 with range/overflow checks, 1 GiB virtual-memory cap, and finite timeouts.
3. Independent exact comparison of all 720 ordinal outputs and all 38,880 next-bowl calls.
4. Stage18 expected-RED preserved exactly on this SHA.
5. Completed CI run/job/log/SHA evidence, downloaded artifact SHA-256, ZIP CRC, strict UTF-8, and manifest verification before PATCH09 acceptance.

No merge, main-branch change, release, or publication is included.
