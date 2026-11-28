# Stage 4 — Discovery 02 acceptance

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH
Date: 2026-11-28
Tested commit: 734e114e0da258417a711d7630fa502e9d71513f
Tested tree: 5453246f00ae46836c73624f5aa1e64cda078d0d
Contract: test/DISCOVERY02_DAY_TAG_PREIMPLEMENTATION_CONTRACT.md

Native run 46187045493, job 141109172969, completed success. GNU Fortran 13.3.0, compile exit 0 (two existing unused-dummy warnings), native exit 0, empty stderr, 30s/1GiB cap. Artifact 15279708823, ZIP SHA256 068c66ae8738c45bf71f3eddf8b0a42d9b653a637051a545cf048a48f9a1115b; downloaded bytes matched upload log and metadata, CRC clean, all nine manifest entries checked, source-commit matched. Five source hashes recorded by CI; not independently rehashed against Git blobs in this review.

Independent exact-integer replay of all 17 actual stdout rows: x=day+15055671, raw=2*abs(x), rank=-2*x for x<0 else 2*x+1; 9 expected RED, 8 MATCH, 8 distinct mirrored collision pairs, foundation raw 0. Read actual test source: inverse rank, clean day_count, invocation route, two isolation checks and exact dispatcher metrics (20 dispatch, 20 validations, zero wrapped errors). Native observation gate PASS, not correction.

Canonical regression jobs completed success on runs 46187045493 and 46187045449; reviewed log excerpts, exact-SHA checkout evidence and ten downloaded archives (all ZIP SHA256 match log and API, CRC clean): 15280042241, 15279579683, 15279549869, 15280243642, 15281246539, 15280445053, 15280355294, 15279669038, 15279947964, 15280460281. Full date 36/36, cache 48/48, canonical year 4399/4399 and 21995 fields, endpoints 8/8 and neighbors 2/2, cache structure 215/215, Patch01 35 cases (7 corrected, 28 preserved), corrective gate six cases (2 raw divergences, 4 raw matches), full-mode entrypoint 58/58. Eight noncanonical legacy diagnostic failures remain disclosed; no full Stage1 re-acceptance claimed.

Verdict: Stage 4 Discovery02 ACCEPTED at tested commit, expected raw defect remains intentionally present. LAST_COMPLETED_STAGE=4. No Patch02 code or new Native claim, no merge/main/release. This acceptance changes documentation only. Next: open Stage 5 Patch02 within original framework; preserve raw observation and implement sign-aware correction separately with independent expected ranks, non-regression, isolation and exact-SHA native gate.
