# Stage22 Discovery11 — shared order memory overwritten by post-stirs
PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH
Status: IMPLEMENTED_NATIVE_PENDING, NOT_ACCEPTED.

## Authority and interpretation

- The original `06-implementation-prompt.md` stage map identifies Stage22 as Discovery11 and Stage23 as Patch11 (lines 975–976).
- The Patch11 specification requires `orderAt46Latch=clone(order)` before the post-stirs and says that the latch is not written again (lines 739–748).
- The sauce lifecycle performs 46 visible drops, then 12 post-stirs. Each post-stir computes a `postOrder`; the successful sauce result returns `queryOrder=clone(ctx.orderAt46Latch)` (lines 3830–3972).
- `nextBowlQueryPatch` finds the queried bowl ID in `sauceResult.queryOrder` and returns its circular successor (lines 3996–4010).
- The normative invariants explicitly require that the order-46 latch is not overwritten by the 12 later stirs and that next-bowl queries use only that latch (lines 4680–4682).

Discovery11 reconstructs the pre-Patch11 legacy failure: a single mutable order-memory slot is overwritten by all 46 drop orders and then by all 12 post-stir orders. The query reads the latest slot, so after the lifecycle it reads STIR_12 rather than the order captured after DROP_46. This is an isolated component reconstruction, not a claim that historical source bytes were recovered.

## Input and output contract

Each of two deterministic fixtures supplies:

- 46 valid permutations of bowl IDs 1..6, one for each drop write;
- 12 valid permutations of bowl IDs 1..6, one for each post-stir write;
- a lexicographic zero-based permutation rank in 0..719 for every supplied order.

The order-memory component validates source/index sequencing and permutation validity. It stores one current order, total/drop/post-stir write counts, and last-source metadata. Every accepted write replaces the same current-order field. It does not retain an order-46 latch. `nextBowlFromOrderMemory` finds the queried ID in that current field and returns the circular successor.

The test harness keeps a separate copy of DROP_46 solely as the independent correct-reference value. That copy is not part of the component under test and is not used by its query routine.

## Deterministic fixtures and expected-red contract

Fixture 1:

- DROP ranks 1..45: `(37*i + 11) mod 720`; DROP_46 rank: `0`.
- STIR ranks 1..11: `(53*s + 101) mod 720`; STIR_12 rank: `1`.
- DROP_46 order: `[1,2,3,4,5,6]`.
- STIR_12 order: `[1,2,3,4,6,5]`.
- Correct-vs-legacy next-bowl divergence is required exactly for queried IDs `[4,5,6]`.

Fixture 2:

- DROP ranks 1..45: `(97*i + 17) mod 720`; DROP_46 rank: `719`.
- STIR ranks 1..11: `(131*s + 5) mod 720`; STIR_12 rank: `23`.
- DROP_46 order: `[6,5,4,3,2,1]`.
- STIR_12 order: `[1,2,6,5,4,3]`.
- Correct-vs-legacy next-bowl divergence is required exactly for queried IDs `[1,2,3]`.

Per fixture, the lifecycle must record exactly 46 drop writes, 12 post-stir writes, and 58 total writes. The final memory source must be STIR_12. Across both fixtures, exactly 6 of 12 query positions must be EXPECTED_RED. EXPECTED_RED is the deliberately reconstructed semantic divergence, not a failed Native process or failed CI job.

## Boundaries and rejection behavior

- Drop writes must be sequential from 1 through 46 and must precede all post-stir writes.
- Post-stir writes must be sequential from 1 through 12 and may begin only after all 46 drop writes.
- Every order must be a permutation of 1..6.
- Unsupported sources, invalid permutations, out-of-sequence writes, and query IDs outside 1..6 are rejected without mutating the memory state.

The Native probe checks duplicate-order, out-of-sequence, invalid-source, lower/upper invalid-query, and early-post-stir controls. The Python oracle independently enumerates all 720 permutations with `itertools.permutations`, constructs the exact ordered output, and compares every line. It imports no DUT code and uses no data, code, fixture, hash, or result from another implementation branch.

## Scope exclusions

This stage observes only the order-memory lifecycle. The 46 drop-order and 12 post-stir-order streams are deterministic local fixtures; this stage does not calculate `oneVisibleDrop`, post-stir bowl arithmetic, or the complete `sauceWithScars` recurrence. It does not implement the Patch11 latch, does not modify Stage16–Stage21 production/test/oracle files, does not accept full Stage01, and does not authorize main/merge/release. Stage23 Patch11 is the later correction: latch the DROP_46 order once and make next-bowl queries use only that immutable latch.

## Local pre-push verification

The isolated probe was compiled locally with GNU Fortran 14.2.0 using `-std=f2018 -Wall -Wextra -fcheck=all -ffree-line-length-none`. Compilation exited 0; the independent oracle self-test reported 11/11; the Native output contained 25 lines; and the independent oracle matched the complete Native output exactly. These are local preflight results only, not GitHub CI or stage acceptance.
