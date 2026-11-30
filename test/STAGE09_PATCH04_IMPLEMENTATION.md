# Stage09 Patch04 — implementation record
PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH
Parent: 67dc546c768a96fa949492949cf670f81f0aa216
Prerequisite: Stage08 ACCEPTED_NATIVE_OBSERVATION on tested SHA 2b09c81c309d4d161808a083ef75bfe92f6ac12f.
Original specification: 06-implementation-prompt.md (2026-08-26), lines 685–693 and 3503–3540.

## Code change

- Added `src/patch04_stones.f90`; `src/discovery04_stones.f90` and the accepted Stage08 probe/oracle remain unchanged.
- `stonePatch` takes an immutable five-field input, snapshots it to `old`, clones it to `garbage`, calls the actual `mutateStonesWrong(i, garbage)` once, and optionally exposes that real sequential result as `legacyRaw`.
- All five fields in `garbage` are then overwritten using only `old` and the row index. No formula reads a previously overwritten field.
- SAVE delegates to the existing `oldRemainder` mechanism and applies Patch01's zero-to-M correction.
- `getStoneTableThroughLegacyBuilder` creates the seed row and routes all 45 transitions through `stonePatch`; optional raw observations are test evidence only.

## Verification contract

The Native probe emits 46 table rows (230 exact table fields including the seed) and 45 computed transitions (225 corrected fields) plus 45 actual legacy-clone rows (225 raw fields). The independent Python oracle computes both paths using arbitrary-precision integers and checks:
- 46/46 table rows and 230/230 exact table fields;
- 225/225 corrected transition fields and 225/225 actual legacy clone fields;
- 45/45 expected legacy divergences, exactly 180/225 fields different, first field unchanged;
- repeated row 2 after row 46 and unchanged caller input;
- Native SAVE boundary identities for M, 2M, 3M and M+1, independently mirrored by Python.

The exact-SHA workflow also re-runs the accepted Stage08 raw observation on this new SHA, verifies the unchanged Stage08 source/probe/oracle blob SHAs, and retains the existing canonical regression workflow. Native and oracle gates are bounded to 1 GiB and 30 seconds; all logs, exit codes, source identities and outputs are SHA256-manifested.

Status: IMPLEMENTED_NATIVE_PENDING. This record does not claim Native PASS or Stage09 acceptance.
No Stage10, main/merge, publication or release.
