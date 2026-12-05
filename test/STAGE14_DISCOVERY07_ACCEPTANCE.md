# Stage14 Discovery07 acceptance — 2026-12-05

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH

Verdict: ACCEPTED_NATIVE_OBSERVATION, bounded Discovery07 contract only. This accepts the historical zero-based grind-table indexing observation. It does not accept Patch07, the complete visible-drop recurrence, or full Stage01.

## Tested source and prerequisite

- Tested commit: b6867159a346884eb906f665a6f0f3c1be4c8cd6
- Tree: 19d2c9b5934ed36d3fc03ff692b8262da487e5f6
- Parent: f392e7956908a1e1cf3a03e85808736e3362bb04
- Ref: refs/heads/Fortran+English
- Accepted prerequisite: Stage13 Patch06 at tested SHA 81f32e63f120fc8846c2b31d1a0586645aff7bf4, acceptance record commit afe993f6996e1381eb71c0f2b936e5b65c397dc9.
- The branch was unprotected; no main update, merge, release, or manual dispatch was performed.

## Accepted Discovery07 contract

The eleven normative visible-grind rows are stored in the historical Fortran table with declared bounds 0:10, without a sentinel. The unchanged consumer requests grind indices 1:11.

The independent oracle transcribes the normative rows independently of the Fortran source. It verifies that:
- requests 1..10 return normative rows 2..11, producing exactly ten shifted rows;
- request 11 exceeds the declared upper bound 10 under GNU Fortran bounds checking;
- the completion marker is not reached.

The accepted observation is exactly 10/10_SHIFTED plus the checked 11 > 10 bounds failure. No correction or sentinel is part of Stage14; that is the separate Stage15 Patch07 contract.

## Stage14 Native evidence

Push workflow run 47505888565 completed/success. Job 145632875508 (stage14-discovery07 / stage14-discovery07-native) completed/success on the exact tested SHA and branch.

The job log records:
- checkout and GITHUB_SHA equality;
- exact accepted Stage13 prerequisite and immutable Stage13 source checks;
- GNU Fortran checked compilation;
- independent oracle self-test 8/8;
- compile exit 0;
- Native exit 2, as expected for the deliberately reproduced bounds failure;
- oracle exit 0;
- STAGE14_DISCOVERY07_EXPECTED_RED=10/10_SHIFTED; FINAL_INDEX=11_OUT_OF_BOUNDS; BOUNDS=0:10;
- STAGE14_DISCOVERY07_NATIVE_GATE_PASS;
- resource record: 0.07 seconds, peak RSS 12,612 KiB, oracle exit 0.

The Native stdout contains exactly ten shifted records. Stderr reports index 11 above the upper bound 10. This nonzero Native exit is the expected-red observation, not a failed workflow.

Artifact:
- ID: 15927062874
- Name: fortran-stage14-discovery07-native-b6867159a346884eb906f665a6f0f3c1be4c8cd6.zip
- Size: 4,720 bytes
- GitHub API digest and upload-log digest: 9c59de0d2f045617ce26205df855c8c1af5997112a17005b4390389738920cce

The archive was independently downloaded. Its SHA-256 matches the API and upload log; ZIP CRC is PASS; all 15/15 manifest entries were independently verified. The archive's source-commit.txt, source-tree.txt, source-parent.txt, and source-ref.txt exactly match the tested commit, tree, parent, and branch. The compile, oracle, and Native exit files are preserved in the archive.

## Stage04–Stage14 Native regression chain

Push run 47505888565 completed/success. Stage04–Stage12 and Stage14 Native jobs were all completed/success: 10/10. Stage13 was skipped by the exact-SHA replay guard and was not rerun.

| Stage | Job ID | Artifact ID | ZIP bytes | Upload/API SHA-256 |
|---|---:|---:|---:|---|
| 04 Discovery02 | 145629943125 | 15926977204 | 2,806 | 3277b19d0ff127492b614d7f3a8733281bef3d33a35b02faab8b6b444cdd7114 |
| 05 Patch02 | 145629942939 | 15926568141 | 2,815 | 35734c47775674e308e061a15759d365f5d627eb08a129f4df291f77261923ec |
| 06 Discovery03 | 145629943172 | 15926329767 | 3,134 | 2f39d4bfcb91b06bdc430cf8b0e04505b4312987a59eeb6792707bcb690d48fc |
| 07 Patch03 | 145631840844 | 15926867710 | 4,365 | 0cdd01bd0f0fa315299f7132ff29cc19a5168863782b1668cb2e2470b3bc7e85 |
| 08 Discovery04 | 145632030131 | 15927201145 | 14,941 | c27c27af4055c90866c4d9a5b4110b12e1e73230d6961d6d7086a81e1db628fe |
| 09 Patch04 | 145632246093 | 15927152310 | 24,931 | d557bedfdd934d5a1e8f8c57033dd3d683e8bc7bb9fee6082d26fffdf6b07c1b |
| 10 Discovery05 | 145632380075 | 15926384825 | 6,205 | b9a84c0ca465c7b7acd549193a701f2caa698f786bdb23b96039c61cae4e1634 |
| 11 Patch05 | 145632533820 | 15927201341 | 6,459 | cce3b313aacb62dffd56b20a379e55e4c3f6b117db34427af3b38afb075a4473 |
| 12 Discovery06 | 145632705319 | 15926763524 | 23,242 | 5490f18f5fa3d1ee3647de46b1cafa6acc5482067c3e60708bac4f0f25a7c7df |
| 14 Discovery07 | 145632875508 | 15927062874 | 4,720 | 9c59de0d2f045617ce26205df855c8c1af5997112a17005b4390389738920cce |

Each Stage04–Stage12 Native job log pins the exact checkout to GITHUB_SHA, runs its stage-specific gate, and uploads its evidence artifact. The artifact metadata reports the same run head SHA; the upload-log digests and API artifact digests agree.

## Canonical Names Lock and supplementary Stage01 QA

Canonical Names Lock run 47505888543 completed/success on the same tested SHA. All 8/8 required canonical jobs completed/success:
- native-compile
- verify
- canonical-ordinal-correction
- independent-seal32-full-unrank
- stage01-full-test-gate
- stage01-gate-cache-structure
- stage01-canonical-full-year
- patch01-native

The same run contains eight failed, two successful, and one skipped jobs explicitly labelled LEGACY diagnostic only. They are not canonical gates and are not represented as PASS.

Selected exact results:
- Stage01 full entrypoint gate: 58/58; explicitly entrypoint-only, not full Stage01 acceptance.
- Stage01 cache-structure gate: 215 assertions, zero failures.
- Canonical full-year check: 21,995/21,995 fields.
- Independent reverse-endpoint check: 4,399/4,399 month IDs and 5/5 Foundation fields; its log explicitly says it is not full Stage01 acceptance.
- Independent full-date differential job 145631796250: wide 9/9 cases and 45/45 fields; boundary 9/9 and 45/45; legacy-offset-zero 18/18 and 90/90. Total: 36/36 cases and 180/180 exact fields. Each suite explicitly labels itself QA-only, not full Stage01 acceptance.
- Same-process cache sequence job 145636339311: 2/2 modes, 48/48 calls, 240/240 exact fields; explicitly QA-only, not full Stage01 acceptance.

No full Stage01 acceptance is inferred from these bounded entrypoint, calendar, reverse-endpoint, full-date, or cache checks.

## Scope and disposition

Stage14 is accepted only as the bounded Discovery07 expected-red observation. The Stage14 implementation, test, independent oracle, and contract remain unchanged. Stage15 Patch07 is separate and begins only after this acceptance. No full visible-drop recurrence, Stage01 acceptance, main update, merge, or release is included.
