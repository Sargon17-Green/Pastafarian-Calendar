# Stage18 Discovery09 acceptance — bounded native observation
PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH
Date: 2026-12-06 (Israel local date; CI executed 2026-12-05 UTC).
Verdict: ACCEPTED_NATIVE_OBSERVATION, not Patch09 and not full Stage01.
Tested commit: ee3d24e25eb609ea9ea6bde9ef0c5bef1d4be928
Tree: bd6b90773149168314d181be27fc0037086b17af
Parent: 4cd320d24bd7446277572b96172e246c18cbe612
Ref: refs/heads/Fortran+English
Contract: test/STAGE18_DISCOVERY09_PREFLIGHT.md
Exact push run 47564225416, job 145813706207 completed/success; canonical run 47564225513 completed/success. Artifact 15950784978, 12372 bytes, SHA256 89a254a83c7603e6ffccbfba89d1da194d78aa2cd561f4325c262e45f36e158a matches upload log and API. Independently downloaded ZIP CRC clean, 23 entries, manifest 22/22 independently rehashed; embedded commit/tree/parent/ref exact. Source hash manifest recorded, not independently rehashed against all repository source bytes.
GNU Fortran 13.3.0, checked compile 0 (two unused dummy warnings in bootstrap), selftest 0, Native 0, oracle 0; native stderr empty. Native 0.18s / 2668 KiB max RSS; compile 1.56s / 31512 KiB; oracle 0.04s / 13588 KiB. Per-process virtual-memory cap 524288 KiB, timeout 60s.
Independent Python replay of downloaded native.stdout using arbitrary precision arithmetic and lexicographic permutations: 1440/1440 rows, 8640/8640 pours, 8640/8640 order IDs, repeats 6/6, reject controls 9/9, SAVE 4/4; exact ordered record comparison, 1460 lines including terminator. Divergence histogram 0:12, 1:108, 2:468, 3:852; active matches 720, active divergences 3600, trailing zeros 4320, divergent rows 1428. These observations establish the isolated fixed-ID bowl defect under the bounded synthetic contract, not full recurrence or corrected production pours.
Required job logs inspected on exact SHA: main 19 success, Stage13 intentionally skipped; Stage04–12 and Stage14–18 Native 14/14; canonical 8/8 required jobs success, 8 LEGACY failures, 2 LEGACY successes, 1 skipped non-gating. Cache sequence 48/48 calls 240/240 fields (artifact 15952642382); full-date differential job completed/success (artifact 15952220875); full-year 4399/4399 month IDs, 21995/21995 fields, 17596/17596 rank IDs; entrypoint 58/58 only. Regression archives not independently downloaded in this adjudication. Full Stage01 NOT_ACCEPTED.
Next: Stage19 Patch09, recover exact original normative alias/position contract and implement independent bounded QA; preserve Stage18 legacy module and probe. Update Stage18 pending-only guard for successor regression, pin this acceptance and tested source; no duplicate run on accepted SHA. No main, merge, release.
