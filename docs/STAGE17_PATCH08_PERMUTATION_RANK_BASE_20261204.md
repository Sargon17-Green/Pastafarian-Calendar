# Stage17 / PATCH08 — PERMUTATION_RANK_BASE

## Authorization and boundary

Stage16/DISCOVERY08 was accepted on its exact tested code SHA. The current owner resume instruction (2026-12-04) directs autonomous progression after accepted gates and requires a measurable contract to be selected when the next stage lacks a detailed contract. This Stage17 scope is the bounded production implementation of the Stage16-discovered rank-base mapping. It does not reinterpret the Stage16-only seeded-fault approval.

No merge, main-branch change, release, or publication is included.

## Production API

- BowlOrderForOrdinal(OneBasedOrdinal: Integer): accepts only integers 1..720 and returns the corresponding lexicographic permutation of bowl identifiers 1..6.
- BowlOrderForDropValue(DropValue: TBigInt): accepts any signed arbitrary-precision integer and returns the permutation selected by the normalized drop mapping.

The public result is a fixed six-element array containing each identifier 1..6 exactly once.

## Normative mapping

For any signed drop value v:

rank1 = ((v - 1) mod 720) + 1

The remainder is the nonnegative remainder in 0..719, including for negative values. The zero-based unrank index is then:

rank0 = rank1 - 1

The production implementation uses factorial-block selection over the remaining identifiers. It does not call or copy the Stage16 test-only seeded adapter.

## Independent oracle and acceptance corpus

The independent Python oracle enumerates all 720 permutations lexicographically with itertools.permutations; it does not reproduce the Pascal factoradic algorithm.

- 720/720 one-based ordinal outputs.
- 720/720 drop-value controls for values 1..720.
- 6,480 signed/large drop mappings: quotient set -3..3 and ±10^35, with offsets 1..720.
- Six fixed permutation anchors: 1, 2, 120, 121, 719, 720.
- Invalid ordinal boundaries 0 and 721 must raise ERangeError.
- Stage16 regression must preserve its explicitly seeded test-only result: 719 expected RED, 0 MATCH, and one rank-720 range rejection. This remains test-only and is not a historical-defect claim.

## Gates

1. Static scope guard: Stage16 normative oracle, Stage16 seeded adapter, Stage16 independent oracle, and src/BigInt.pas remain byte-identical to the accepted parent.
2. Native build and run on Free Pascal 3.2.2, with compiler range/overflow checks, a 1 GiB virtual-memory cap, and finite timeouts.
3. Independent exact comparison of all 720 ordinal outputs and 6,480 drop mappings.
4. Separate Stage16 seeded-RED regression on the new commit.
5. Existing accepted-stage regressions (Stages 05/07/09/11/12-historical/13/15) and the exact-SHA Stage01/02/03 plus Canonical Names Lock workflows.
6. Completed run/job/log/SHA evidence, downloaded artifact SHA-256, ZIP CRC, strict UTF-8, and internal manifest verification before Stage17 acceptance.

Stage17 remains NOT_ACCEPTED until every applicable gate is reviewed on the exact source SHA.
