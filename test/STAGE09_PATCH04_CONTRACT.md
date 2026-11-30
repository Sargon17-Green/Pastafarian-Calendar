# Stage09 — Patch04 implementation
PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH
Parent: 67dc546c768a96fa949492949cf670f81f0aa216
Prerequisite: Stage08 ACCEPTED_NATIVE_OBSERVATION on tested SHA 2b09c81c309d4d161808a083ef75bfe92f6ac12f.
Original specification: 06-implementation-prompt.md (2026-08-26), Patch04 and stone-builder pseudocode at lines 685–693 and 3503–3540.

## Implementation contract

For each input row index i in [2,46] and five BigInt fields S=(w,b,s,m,r):

1. Snapshot all five input values into a distinct `old(5)` array.
2. Deep-copy S into `garbage(5)` and invoke the real `mutateStonesWrong(i, garbage)` exactly once.
3. Preserve the actual sequential legacy result in the optional `legacyRaw` observation output before overwriting `garbage`.
4. Overwrite all five `garbage` fields. Every formula reads only from `old` and i:
   - w' = SAVE(old.w² + 3·old.b + i)
   - b' = SAVE(old.b² + 5·old.s + old.w)
   - s' = SAVE(old.s² + 7·old.m + old.b)
   - m' = SAVE(old.m² + 11·old.r + old.s)
   - r' = SAVE(old.r² + 13·old.w + old.m)
5. Return the overwritten clone. The historical `mutateStonesWrong` source is not modified.

SAVE uses the existing `oldRemainder` legacy mechanism and Patch01's zero-to-M correction, with M=2^127−1. No machine-integer conversion is used for state or intermediate arithmetic.

`getStoneTableThroughLegacyBuilder` starts with (17,29,43,71,101), stores it as row 1, and builds rows 2..46 only by calling `stonePatch`. Its optional raw-output matrix exposes the actual legacy clone result for every transition without changing the returned corrected table.

## Independent oracle and acceptance gates

- A separate Python arbitrary-precision oracle computes both simultaneous Patch04 rows and sequential legacy clone rows from the seed; it imports no Fortran or cross-branch code.
- Verify all 46 table rows (230 exact fields), all 45 legacy clone outputs (225 exact fields), and exactly one actual legacy call per transition by the single static call site plus 45 matching raw rows.
- Require 45/45 rows with the expected legacy divergence, 180/225 differing raw fields, and the first field unchanged in the legacy observation.
- Repeat row 2 after row 46; the repeated corrected and raw results must match their original observations, and the caller's seed must remain unchanged.
- Check SAVE boundary identities for M, 2M, 3M and M+1 in Native code and the independent Python oracle.
- Re-run the accepted Stage08 raw observation on this new source SHA; its source module, Native probe and independent oracle blobs remain unchanged.
- The reusable Native workflow is called by the existing push workflow only after Stage08 succeeds. Exact SHA/tree and source hashes are recorded. GNU Fortran compile and both Native/oracle runs are bounded by 1 GiB and 30 seconds; stderr must be empty and all evidence files are SHA256-manifested.
- Existing canonical regression jobs remain in the same push workflow. Their legacy diagnostic failures remain disclosed and are not promoted to canonical gates.

No Stage10, main-branch change, merge, publication or release.
