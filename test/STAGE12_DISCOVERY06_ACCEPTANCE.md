# Stage12 Discovery06 acceptance — 2026-12-04

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH

Verdict: ACCEPTED_NATIVE_OBSERVATION, bounded contract only. This acceptance covers the exact positive-only raw-history observation contract below; it does not claim a full visible-drop recurrence, full Stage01 acceptance, or any Stage13 behavior.

Tested commit: f43df135cc1ed7fbab1d9e35d469465a279e423b
Tree: bddcc3e9310f1fe0515e261fa79945bf64a1c019
Parent: e4c0fdc8a644e6ae4dfd08d907f4530a7cd2e90f
Ref: refs/heads/Fortran+English

## Native evidence

Push workflow run 47396233439 completed/success on the exact tested SHA. Reusable job 145268961989 (stage12-discovery06 / stage12-discovery06-native) completed/success; all eight job steps completed/success. The job log identifies the reusable workflow at refs/heads/Fortran+English and the exact commit above.

Artifact: 15876221362, fortran-stage12-discovery06-native-f43df135cc1ed7fbab1d9e35d469465a279e423b.zip, 23,241 bytes. GitHub API digest and upload-log digest both equal SHA256 63c1ed0ee1de38fe967d2f8d57207e6e6f3f57c8e33613e68209dee9807add7f. Independently downloaded archive: SHA256 matches, ZIP CRC test PASS, 87 members, manifest 86/86 entries independently verified. source-commit, source-tree, source-parent and source-ref match the tested commit/tree/parent/ref. Nine source SHA256 entries are recorded in source-sha256.txt.

GNU Fortran 13.3.0. Compile exit 0 with empty compile log. Independent oracle exit 0. Positive path: 127/127 exact ordered output for vector 1, 127/127 for vector 2, and 127/127 on repeat with vector 1; all exits 0 and stderr empty. Negative path: 22/22 isolated checked lower-bound failures across both vectors, each with the exact attempted value, slot and discovery06_history.f90 diagnostic; all expected processes exit nonzero. All hidden timeline slots -6..0 are covered.

Oracle summary: STAGE12_EXPECTED_MATCH=254/254; REPEAT=127/127; EXPECTED_RED=22/22; HIDDEN_SLOTS=7/7. Native gate marker: STAGE12_DISCOVERY06_NATIVE_GATE_PASS. Aggregate measured runtime 0.13 s; peak RSS 12,688 KiB. Workflow limits: 3 s per process, 30 s aggregate, 1 GiB address-space.

## Canonical regressions

Canonical Names Lock run 47396233591 completed/success on the same tested SHA and branch. All 8/8 required canonical jobs completed/success. The same push run 47396233439 also completed/success with Stage04–Stage11 Native jobs 8/8 completed/success, each logging the exact tested SHA.

Selected canonical evidence:
- Stage04 Discovery02: 17 cases, 9 expected raw divergences, 8 matches, collision/isolation/metrics checks PASS.
- Stage05 Patch02: Native gate PASS.
- Stage06 Discovery03: 20 cases, 13 expected raw divergences, 7 matches, chronological-red 17, isolation/metrics PASS.
- Stage07 Patch03: Native gate and independent oracle PASS.
- Stage08 Discovery04: 46 raw observations, 45 expected RED, 180/225 divergent fields, repeat PASS.
- Stage09 Patch04: 45/45, table 46/46, legacy clone 45/45, 225 fields, 45 expected RED, 180/225 divergent fields, repeat/isolation/SAVE-boundary checks PASS.
- Stage10 Discovery05: 3/3 cases, stones 7/7, storage/direct 21/21, 18 expected RED and 3 matches, repeat/isolation/changed-input/SAVE-boundary checks PASS.
- Stage11 Patch05: 21/21, corrected 18/18, preserved 3/3, repeat/changed/after each 21/21; Native gate PASS.
- Stage01 cache-structure regression: 215 assertions, 0 failures.
- Stage01 full entrypoint gate: 58/58, explicitly entrypoint-only and not full Stage01 acceptance.
- Canonical full-year and independent reverse-endpoint checks: 4,399/4,399 month IDs; reverse endpoint count SHA256 c6d66ea1cf3aa809393bcee7b3232a2f5ff8705897f1016f6d8532d7800d5ab3; independent full-unrank comparison passed with five Foundation fields. The evidence explicitly retains full_stage1_accepted=false.

The Canonical Names Lock run also contains eight failed, two successful and one skipped LEGACY diagnostic-only jobs using pinned historical fixtures. These are labelled noncanonical and are not the Stage12 acceptance gates; they remain disclosed and are not represented as passing. No broad Stage01 acceptance is inferred from the partial Stage01 checks.

No manual dispatch or rerun was issued. This acceptance changes documentation only; no algorithm/source change, Stage13 implementation, main update, merge or release.

## Next

Recover and verify the exact Stage13 source specification, then define its branch-local measurable contract and independent oracle before any Stage13 implementation. Do not infer Stage13 behavior from this Stage12 contract.
