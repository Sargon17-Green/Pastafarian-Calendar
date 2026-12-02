# Stage10 — Discovery05: reversed hidden-drop storage

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH  
Prerequisite: Stage09 `ACCEPTED_NATIVE_PATCH` on `62427089dcff5132eda703a8a8aaf1561c746528`.  
Original specification: `06-implementation-prompt.md` (2026-08-26), hidden coefficient and build equations at lines 1841–1898; reversed legacy catalog and storage at lines 3544–3574; Stage10/11 separation at lines 347–369 and 961–966.

## Discovery contract

Stage10 must expose the real legacy storage defect and the uncorrected reader. It must not implement the Stage11 index translation.

Input:
- `counts(1:5)` are nonnegative arbitrary-precision integers in the order action, target, distance, connection, direction.
- `stones(1:5,1:7)` are the first seven rows returned by the accepted Stage09 `getStoneTableThroughLegacyBuilder`, with fields wheat, barley, salt, bitter, red.
- `M = 2^127 - 1`; `SAVE(x) = ((x - 1) mod M) + 1`.

For each near-first hidden identity `k=1..7`, use coefficients:
`(3,4,6,8)`, `(5,7,10,12)`, `(7,10,14,16)`, `(9,13,18,20)`, `(11,16,22,24)`, `(13,19,26,28)`, `(15,22,30,32)`.

Compute:
1. `x = SAVE(action + a*target + b*distance + c*connection + d*direction + sum(stones(:,k)))`.
2. For grind `g=1..7`, with stone sequence wheat, barley, salt, bitter, red, wheat, barley:
   `x = SAVE(x*x + 3*x + stones(stoneKind(g),k) + g)`.

The legacy coefficient catalog itself remains physically reversed (hidden7 through hidden1). Coefficient lookup may select the correct coefficient for the near-first identity, but the storage defect must be real: `legacy_hidden(8-k) = near_first(k)`. The intentionally wrong direct 1-based reader must return `legacy_hidden(index)` unchanged. Do not reverse the array after writing it and do not introduce `hiddenByNearness`, an `8-k` reader, or any Stage11 translator.

## Independent oracle and measurable gates

The Python oracle independently regenerates Stage09 stone rows 1–7 from the seed and simultaneous Patch04 equations, then evaluates the hidden-drop equations with Python arbitrary-precision integers. It imports no Fortran code or fixtures from another branch.

Three frozen count vectors:
- `(1,1,1,1,1)`
- `(3,5,7,11,13)`
- `(M,M-1,1,2,3)`

The frozen near-first anchors are recorded in `STAGE10_DISCOVERY05_PREFLIGHT.md`. For every vector:
- all seven near-first values must be distinct;
- physical storage slots 1–7 must equal the near-first values in reverse order;
- direct reads 1–7 must equal the actual physical storage values, not oracle-substituted values;
- exactly six direct positions must differ from the normative near-first positions and the middle position 4 must match.

Across the three vectors the required census is 18 RED / 3 MATCH. Also verify all seven Stage09 stone rows, a repeated identical call, changed-action input isolation, unchanged caller inputs, every direct-reader slot 1–7, and SAVE identities for `M`, `2M`, `3M`, and `M+1`.

The exact-SHA Native workflow must compile with GNU Fortran, enforce 1 GiB and 30-second compile/run bounds, capture stdout/stderr/exit codes and source hashes, and upload a SHA256-manifested artifact. The existing Stage09 workflow is a prerequisite and must still pass on the new SHA. Existing canonical regression jobs in `stage01-canonical-scroll-stir.yml` must also complete successfully before Stage10 can be accepted.

Stage10 acceptance is an observation only: actual reversed storage and the wrong direct reader are intentionally left unfixed. No Stage11, main, merge, publication, or release.
