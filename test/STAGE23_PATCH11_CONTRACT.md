# Stage23 Patch11 — immutable DROP_46 order latch

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH
Status: IMPLEMENTED_NATIVE_PENDING, NOT_ACCEPTED.

## Authority and scope

The branch implementation prompt defines Patch11 as saving `orderAt46Latch = clone(order)` immediately after accepted `DROP_46`, before the twelve post-stirs. The latch is saved once and is never written again. Patch11 is the latch correction only. It does **not** implement the separate Patch12 next-bowl-by-ID successor lookup; no `nextBowlFromPatch11OrderMemory` production API is introduced here.

Stage22 is accepted at tested source `84bd288a3caede29eed9ea0e5504f5d7ce4ccccc`, with acceptance record blob `9a73644db1aec62b7c489b1b0b9c66dddbb451c2`. Its legacy module `src/discovery11_order_memory.f90`, Stage22 tests, oracle, and contract are immutable prerequisites and must remain byte-identical.

## Implementation contract

- `Patch11OrderMemory` owns an unchanged `OrderMemory` plus a private six-element order-46 latch and an initialized flag.
- Every write is first delegated to the original `writeOrderMemory`; its validation, sequencing, status codes, counters, and mutable legacy slot remain unchanged.
- Only a successfully accepted `(ORDER_SOURCE_DROP, source_index=46)` write may initialize the latch. The order is copied once; later post-stir writes update the wrapped legacy memory but cannot alter the latch.
- `copyOrderAt46Latch` returns the saved six-element order, or status 4 and a zeroed output before the latch exists. Read-only inspection exposes both the latch and the wrapped legacy current order.
- Reset clears both the wrapped legacy state and the latch. Rejected writes must not mutate either state.
- The legacy `nextBowlFromOrderMemory` is retained only as a diagnostic in these probes. Test code derives the correct successor from the latched permutation to preserve Stage22 expected-red evidence. That test oracle is not a production Patch12 implementation.

## Bounded fixture gate

The two accepted Stage22 fixtures are replayed unchanged: 46 drop writes and 12 post-stir writes per fixture. The latch is checked immediately after `DROP_46` and after each of the twelve post-stirs: 13 checks per fixture, 26 total. The wrapped legacy memory must still report 58 accepted writes and finish at `STIR_12`.

The bounded output must preserve the complete Stage22 output prefix byte-for-line (25 lines) and append exactly one new row: `PATCH11_LATCH|0`. The six legacy final-state expected-red positions remain unchanged: fixture 1 IDs 4,5,6; fixture 2 IDs 1,2,3. The bounded probe also retains the Stage22 rejected-write and invalid-query controls.

## Exhaustive gate

All 720 lexicographic permutations are tested as the `DROP_46` latch. Each lifecycle accepts 46 drops and 12 post-stirs. The latch is checked at `DROP_46` and after each post-stir: 9,360/9,360 checks. The independent test oracle derives 56,160 latch-reference successor values; the legacy diagnostic query retains 51,840 expected divergences over the twelve post-stir states. Ten rejection/reset controls are exercised per permutation.

Required totals:
- 720/720 `DROP_46` permutations
- 41,760/41,760 accepted writes
- 9,360/9,360 immutable-latch checks
- 56,160/56,160 latch-reference queries
- 51,840/51,840 legacy diagnostic divergences
- 7,200/7,200 rejection controls

The Python oracle independently enumerates `itertools.permutations`, derives the expected output without importing or calling the Fortran DUT, checks the bounded Stage22 prefix and single Patch11 row, and compares the complete ordered Native output of both probes byte-for-line.

## Acceptance boundary

Container preflight is not Native CI. Stage23 remains NOT_ACCEPTED until the automatic push workflow completes on the exact commit, both Stage23 Native probes and the independent oracle pass, and the Stage16/17/21/22 regression jobs and required canonical jobs are adjudicated. Patch12 and full Stage01 remain NOT_ACCEPTED. Do not rerun the already accepted Stage22 Native probe or manually dispatch duplicate workflows.
