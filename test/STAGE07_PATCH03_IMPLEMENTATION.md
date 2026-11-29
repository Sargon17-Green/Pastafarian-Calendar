# Stage 7 Patch03 implementation
PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH
Parent: 1c13adb102d922908b1cb5d597098a05f4c5e2b5
Stage06 prerequisite: ACCEPTED_NATIVE_OBSERVATION on tested SHA 655e743cca692757ed0114e204544892aa019ecc, separately recorded in test/STAGE06_DISCOVERY03_ACCEPTANCE.md and DEVELOPMENT_STAGE.md.
Original contract: 06-implementation-prompt.md, Patch03 pseudocode at lines 668–680 and 3473–3487.

## Measured contract
Inputs are signed arbitrary-precision BigInt day numbers c and t. Discovery03 remains the sole source of the raw historical distance:
legacyRaw = abs(Patch02Tag(c) - Patch02Tag(t)).
Patch03 copies that value into its invocation-local legacyDistance, computes chronologicalDistance = abs(t-c), and, only when the two differ, replaces legacyDistance with chronologicalDistance. The returned inclusive distance is always legacyDistance + 1. The nested Discovery03 rawDistance and trace remain unchanged and observable.

The wrapper is invocation-owned: each Patch03Context owns one Discovery03Context, its corrected/effective distance, chronological distance, inclusive distance, correction flag, phase, call count and trace. No global mutable state and no conversion of BigInt values to machine integers.

## Independent oracle and boundaries
The 20 ordered pairs are a new branch-local fixture: equality at the foundation and on either side; adjacent and same-side dates; symmetric and asymmetric opposite-side pairs; reversals; and signed values around 10^40. Literal tags/raw/chronological/inclusive expectations are checked by the Fortran Native gate and clean day_count oracle. A separate Python arbitrary-precision oracle recomputes Patch02 tags from the piecewise formula and independently verifies every printed Native row.
Expected census: 16 raw-distance corrections, 4 unchanged raw distances; every final distance equals abs(t-c)+1. The Native gate also checks two-context isolation/reuse, preservation of the Discovery03 raw observation, exactly one legacy distance call per invocation, 46 bootstrap dispatches, 46 validations and zero wrapped errors.

## Bounded execution
The reusable workflow is called only by the existing push caller after Stage06 succeeds. It verifies the Stage06 acceptance record, exact github.sha checkout and source hashes; compiles with GNU Fortran; applies a 1 GiB address-space cap and 30-second Native timeout; requires empty Native stderr; and uploads a 13-entry SHA256 manifest with logs, exits, oracle output and source identity. No workflow_dispatch, manual dispatch, merge, main-branch change or release.

Status: IMPLEMENTED_NATIVE_PENDING. This document and implementation do not claim Native PASS or Stage07 acceptance.
