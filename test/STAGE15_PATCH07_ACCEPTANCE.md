# Stage15 Patch07 acceptance — 2026-12-05

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH

Verdict: **ACCEPTED_NATIVE_PATCH**, bounded sentinel-preserving grind-table adapter only. This accepts Patch07's permanent index-0 sentinel and exact real grind rows 1..11. It does not accept the complete visible-drop recurrence, full Stage01, or any later stage.

## Tested source and prerequisites

- Tested commit: `62db3afa469f23e0dca74cc7f84675d9b9742389`
- Tree: `69ebb5b8478ba6b96e1f2e89671fe357c8717ac4`
- Parent: `584c66dd5792e73728fb8c86354adddf71cfcb20`
- Ref: `refs/heads/Fortran+English`
- Accepted Stage14 prerequisite: `b6867159a346884eb906f665a6f0f3c1be4c8cd6`, bounded Discovery07 observation.
- Accepted Stage13 prerequisite: `81f32e63f120fc8846c2b31d1a0586645aff7bf4`; the exact-SHA Stage13 job was skipped, not rerun.
- The two commits after the original Patch07 implementation (`584c66d`, `62db3af`) modify only `.github/workflows/fortran-stage15-patch07.yml`; the Stage15 implementation, Native probe, oracle and contract were not changed.

## Preflight correction

The first exact-SHA run on the original implementation commit (`47516103490`) failed before compiler installation. The cause was a false immutable-source comparison: the Stage13 diff included `test/STAGE13_PATCH06_ACCEPTANCE.md`, a documentation-only acceptance record created after the tested Stage13 source SHA. Its current blob was already independently pinned by an exact SHA check.

The workflow now excludes that post-tested acceptance document from the source diff while retaining its explicit blob pin. The remaining Stage13 source, contract, test and workflow paths were checked against the tested SHA and were byte-identical. A follow-up workflow-only commit removed a comment that would have broken the shell line continuation. The current exact-SHA preflight passed. No algorithm or Fortran source changed in either fix commit.

## Stage15 Native evidence

Push run `47522466843`; job `145682868464` (`stage15-patch07 / stage15-patch07-native`) completed/success on the exact tested SHA and branch. All job steps completed/success, including exact-source preflight, checked compilation, independent oracle, manifest and artifact upload.

Observed results:

- GNU Fortran checked compile exit: **0**
- Native exit: **0**
- Independent oracle exit: **0**
- Oracle self-test: **12/12**
- Sentinel: **1/1**
- Real grinds: **11/11**
- Exact ordered rows: **11/11**
- Native stderr: empty
- Resource record: 0.04 seconds, MAXRSS 12,568 KiB
- Native output includes bounds `0:11`, the exact all-zero sentinel at index 0, and the eleven exact normative rows at indices 1..11, followed by the completion marker.

Artifact:

- ID: `15934015244`
- Name: `fortran-stage15-patch07-native-62db3afa469f23e0dca74cc7f84675d9b9742389.zip`
- Size: 3,910 bytes
- GitHub upload/API digest and independently downloaded archive SHA-256: `2fbb118eaf073228ebea8cb2be14d7ee8e074362c83134518c67334ec1ff387c`
- ZIP CRC: PASS
- Manifest: **15/15**, independently verified
- Embedded source commit, tree, parent and ref exactly match the tested commit.

## Stage14 regression and earlier Native chain

The same push run completed Stage14 Discovery07 job `145682779439` successfully. It retained the expected-red observation: compile exit 0, Native exit 2, oracle exit 0, oracle self-test 8/8, ten shifted rows, and the checked index-11-above-upper-bound-10 failure. Its artifact (`15933264645`, 4,712 bytes, SHA-256 `0359469adccc055307c5968b113a2b068a39eb00917ca0c06f05b9b8ca802979`) was independently downloaded; ZIP CRC PASS and manifest 15/15.

Stage04–Stage12 and Stage14 Native regression jobs were all completed/success: **10/10**. Stage13 was skipped by the exact-SHA guard. The ten regression artifacts were independently downloaded and checked against their upload/API digests; all ZIP CRCs and all manifest entries passed.

| Stage | Job ID | Artifact ID | ZIP bytes | SHA-256 | Manifest |
|---|---:|---:|---:|---|---:|
| 04 Discovery02 | 145681645768 | 15933099889 | 2,806 | `74982fe5d38b4738fe92168b86eb71793f757ae212ffab4547b533b2d1bee498` | 9/9 |
| 05 Patch02 | 145681645749 | 15933422537 | 2,819 | `9a24188ea960dce606b69446ab7af5b1839a3cd538973734b96b5873d8ed8239` | 9/9 |
| 06 Discovery03 | 145681645699 | 15933773316 | 3,136 | `4e577d8a1d5d7f54e135c485369ce24143bef19f7d9fd91d1f6e31bba0ec7600` | 10/10 |
| 07 Patch03 | 145681787251 | 15933169779 | 4,368 | `e917549345b1023eed35233a0ba2a43c837a2d754a31a5a19d6eb5ab186d80c4` | 13/13 |
| 08 Discovery04 | 145681918350 | 15933169925 | 14,943 | `a9bb75a1188da9489e6733101666112dd42e66c3b7564b61b75e1673beee5eaf` | 12/12 |
| 09 Patch04 | 145682174622 | 15933013757 | 24,931 | `617e2000877a47cc14c376308946801b6eb83aab6966a92fb634dc3c33d2cb8b` | 20/20 |
| 10 Discovery05 | 145682423766 | 15934075146 | 6,202 | `2b49cb3d72ec446640b9c98782650855efe1dd2e621812b55a4892135c8acb19` | 15/15 |
| 11 Patch05 | 145682581453 | 15933123524 | 6,459 | `0ed44f482ee14f2cb11f55dcd59a5a63309ebab837db6ba94a8aa3133df2ecdc` | 15/15 |
| 12 Discovery06 | 145682669788 | 15934020157 | 23,235 | `508979ca8816e43f387d3c0f97192fc1ffb94db296f0b2e012d7027749ea9cb3` | 86/86 |
| 14 Discovery07 | 145682779439 | 15933264645 | 4,712 | `0359469adccc055307c5968b113a2b068a39eb00917ca0c06f05b9b8ca802979` | 15/15 |

Every listed job log pins the exact checkout to `GITHUB_SHA`, records its stage gate PASS, and uploads an artifact. Artifact metadata identifies the same run, branch and HEAD. Stage14's Native exit 2 is the specified expected-red result, not a failed job.

## Canonical Names Lock

Canonical Names Lock run `47522466880` completed/success on the same SHA. All **8/8 required jobs** completed/success:

| Required job | Job ID | Result |
|---|---:|---|
| verify | 145681645907 | success |
| native-compile | 145681646141 | success |
| patch01-native | 145681646154 | success |
| stage01-full-test-gate | 145681646175 | success |
| stage01-gate-cache-structure | 145681646190 | success |
| stage01-canonical-full-year | 145681646243 | success |
| canonical-ordinal-correction | 145681646255 | success |
| independent-seal32-full-unrank | 145681646324 | success |

Supplementary evidence: Stage01 entrypoint gate 58/58 (entrypoint only); extreme arithmetic boundary 6/6, expected overflow rejections 2/2, invalid-input rejections 13/13; cache structure 215 assertions with zero failures; full-year 4,399/4,399 month IDs, 21,995/21,995 fields and 17,596/17,596 rank IDs; reverse endpoint 4,399/4,399 month IDs and 5/5 foundation fields.

Required artifacts were independently downloaded and checked against upload/API digests. All ZIP CRCs passed; ordinal-correction manifest 13/13 and Patch01 manifest 6/6. The cache, full-year and reverse-endpoint artifacts have no internal manifest; their ZIP CRC, API digest and embedded source SHA were verified.

Eight LEGACY diagnostic-only jobs failed, two succeeded and one was skipped. These are explicitly non-gating; the canonical run itself completed/success. The eight required jobs above are the acceptance gate.

## Scope and non-claims

- The separate full-date differential job `145681840263` in main run `47522466843` remained in progress at the acceptance snapshot. No result is claimed for it; it is not a prerequisite in the Stage15 contract or Stage15 job dependency graph.
- Full Stage01 is **NOT ACCEPTED**. The 58/58 entrypoint, full-year and reverse-endpoint checks do not constitute full Stage01 acceptance.
- Stage15 acceptance is limited to the sentinel-preserving table adapter. It does not accept the complete visible-drop recurrence or Stage16.
- No Stage13 rerun, manual dispatch, merge, main-branch update or release was performed.
- The only acceptance changes are this record and the Stage15 state fields in `DEVELOPMENT_STAGE.md`, committed documentation-only with `[skip ci]`.
