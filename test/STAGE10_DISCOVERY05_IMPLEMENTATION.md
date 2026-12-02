# Stage10 Discovery05 — implementation record

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH  
Parent: `6fe4dd96b8c886b17248525085c0ac8339408414`  
Prerequisite: Stage09 `ACCEPTED_NATIVE_PATCH` on `62427089dcff5132eda703a8a8aaf1561c746528`.

## Code change

- Added `src/discovery05_hidden.f90`.
- The coefficient table is retained in its specified farthest-to-nearest physical order. `makeHiddenNearFirst` selects the coefficient row needed to calculate each normative near-first identity.
- `buildHiddenWithBackwardStorage` performs the actual legacy write `legacy_hidden(8-k) = makeHiddenNearFirst(k,...)`, leaving the physical array reversed.
- `readHiddenDirect` intentionally reads `legacy_hidden(index)` without translation. No Stage11 helper or patch was introduced.
- Added `test/stage10_discovery05.f90`, which uses the accepted Stage09 builder, emits the actual seven physical slots and direct reads, repeats each call, tests changed inputs and input immutability, and exercises the four SAVE boundaries.
- Added `test/stage10_discovery05_oracle.py`, a separate Python arbitrary-precision oracle. It independently regenerates Stage09 rows 1–7, checks the frozen three-vector anchors, all storage and direct-reader values, and the 18 RED / 3 MATCH census.
- Added a reusable exact-SHA Native workflow and connected it after the Stage09 Native prerequisite. The Stage09 workflow precondition now reflects its already accepted status so that the accepted Stage09 implementation can be revalidated as a regression on the Stage10 SHA.

## Verification state

The source, Native probe, independent oracle, contract, and workflow are implemented. A local syntax/behavior smoke test using an isolated temporary decimal-arithmetic support harness passed all three vectors and the frozen anchors. This is not the repository's GNU Fortran Native gate and is not acceptance evidence.

Status: `IMPLEMENTED_NATIVE_PENDING`. Native and canonical CI results must be read from completed runs, exact jobs, logs, SHA and artifacts. No Stage10 acceptance is claimed here.
No Stage11, main/merge, publication or release.
