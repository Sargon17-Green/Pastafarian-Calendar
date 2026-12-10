# Stage23 Patch11 — immutable DROP_46 order latch

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH
Status: IMPLEMENTED_NATIVE_PENDING, NOT_ACCEPTED.

## Authority and scope

The original implementation prompt defines Patch11 as capturing `orderAt46Latch=clone(order)` immediately after DROP_46 and before the twelve post-stirs; the latch is never written again. The authoritative next-bowl query finds the queried bowl ID in that latch and returns its circular successor. The stage map identifies Stage23 as Patch11. This stage corrects only the order-memory/query defect reconstructed by the accepted Stage22 Discovery11. It does not implement the complete visible-drop or sauce recurrence, Stage24, Stage01 acceptance, main, merge, or release.

Stage22 is accepted at tested source `84bd288a3caede29eed9ea0e5504f5d7ce4ccccc`, with acceptance record blob `9a73644db1aec62b7c489b1b0b9c66dddbb451c2`. Its legacy module `src/discovery11_order_memory.f90` is an immutable prerequisite and must remain byte-identical.

## Implementation contract

- `Patch11OrderMemory` owns an unchanged `OrderMemory` plus a private six-element order-46 latch and an initialized flag.
- Every write is first passed to the original `writeOrderMemory`; its validation, sequencing, status codes, counters, and mutable legacy slot remain unchanged.
- Only a successfully accepted `(ORDER_SOURCE_DROP, source_index=46)` write may initialize the latch. The latch is copied once and is never changed by any later post-stir write.
- `nextBowlFromPatch11OrderMemory` reads only the immutable latch and returns the circular successor of the queried ID. It does not query the mutable legacy slot.
- Reset clears both the wrapped legacy state and the latch. Read-only inspection exposes the latch and legacy current order for tests; it cannot mutate either.
- Rejected writes must not mutate either state. Status meanings remain those of Stage22: invalid source 1, invalid permutation 2, invalid sequence/source index 3, unavailable latch or invalid query ID 4, absent ID 5.

## Bounded fixture gate

The two deterministic Stage22 fixtures are replayed unchanged: 46 drop writes and 12 post-stir writes per fixture. The latch is checked immediately after DROP_46 and after each of the twelve post-stirs. Six queries at each of thirteen lifecycle checkpoints yield 78 patched queries per fixture and 156 total; every patched query must match the DROP_46 latch. At the final STIR_12 state the legacy query must retain exactly the accepted Stage22 expected-red positions: fixture 1 IDs 4,5,6; fixture 2 IDs 1,2,3. Thus the patch corrects 12/12 final queries while preserving the six legacy divergences as diagnostic evidence.

The bounded probe also checks duplicate DROP_46 rejection, pre-latch query rejection, invalid source, invalid permutation, out-of-sequence drop, early post-stir, invalid query IDs 0 and 7, and reset clearing the latch.

## Exhaustive gate

All 720 lexicographic permutations are tested as the DROP_46 latch. Each lifecycle accepts 46 drops and 12 post-stirs. The twelve post-stir orders are cyclic rotations of the reversed latch; their successor relation is opposite to the latch, giving 72 legacy divergences across the twelve post-stir checkpoints while the patched path remains correct at all 78 queries. Ten rejection controls are exercised per permutation.

Required totals:
- 720/720 DROP_46 permutations
- 41,760/41,760 accepted writes
- 56,160/56,160 patched query matches
- 51,840/51,840 legacy diagnostic divergences
- 7,200/7,200 rejection controls

The Python oracle independently enumerates `itertools.permutations`, derives the expected output without importing or calling the Fortran DUT, and compares the complete ordered Native output of both probes byte-for-line.

## Acceptance boundary

Local bounded preflight is not Native CI. Stage23 remains NOT_ACCEPTED until the automatic push workflow completes on the exact commit, both Stage23 Native probes and the independent oracle pass, and the Stage16/17/21/22 regression jobs and required canonical jobs are adjudicated. Stage01 remains NOT_ACCEPTED. Do not rerun the already accepted Stage22 Native probe or manually dispatch duplicate workflows.
