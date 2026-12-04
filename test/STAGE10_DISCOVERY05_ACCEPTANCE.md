# Stage10 — Discovery05 acceptance

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH  
Verdict: ACCEPTED_NATIVE_OBSERVATION (Stage10 only; not Stage01 full acceptance).  
Tested branch: `Fortran+English`  
Tested commit: `86d0c93237818728146de0de16ef4c734a692c41`  
Tested tree: `5ef7855a105c871f9afe8534ab49323ec95131a7`  
Parent: `9bdc7402e9125fde7858bb7553271ce9330584c1`  
Source ref: `refs/heads/Fortran+English`

## Stage10 Native gate

Automatic push run: [47276631194](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47276631194)  
Job: `stage10-discovery05-native`, job ID `144852703637`, completed/success.  
Artifact: `15814285727`, ZIP SHA256 `2122b8f3af16008e8099756278a7b8be2d3795a5ea03ca5b18e2cba361e1e184`.

- Exact commit, tree, parent and branch ref recorded in the artifact and checked against the live branch.
- GNU Fortran compile, Native probe and independent Oracle exits: 0 / 0 / 0.
- Native stderr empty; configured 1 GiB address-space and 30-second compile/run bounds.
- Runtime: 0.08 seconds; peak RSS: 13,132 KiB.
- ZIP CRC passed; all 15 manifest entries independently rehashed and verified.
- Oracle self-test: 3/3 vectors, 21/21 frozen anchors, expected census 18 RED / 3 MATCH.
- Independent replay from the normative equations and Stage09 simultaneous Patch04 recurrence reproduced the Native output:
  - Stage09 stone rows 7/7;
  - reversed physical storage 21/21;
  - direct reads equal actual physical slots 21/21;
  - repeat determinism 3/3;
  - input isolation 3/3;
  - changed-action isolation 3/3;
  - SAVE boundaries M, 2M, 3M, M+1: 4/4;
  - normative divergence census: 18 RED / 3 MATCH.

The observation is intentionally not a fix: the legacy catalog remains reversed, the actual writer stores `legacy_hidden(8-k)`, and `readHiddenDirect` reads `legacy_hidden(index)` unchanged. No Stage11 translator, `hiddenByNearness`, or corrective read path was introduced.

## Earlier-stage Native regressions on the tested SHA

The same push run completed all Stage04–Stage10 Native jobs successfully. Stage04–Stage09 remain regression evidence on this SHA; their historical accepted tested SHAs are not overwritten.

| Stage | Artifact ID | ZIP SHA256 | Manifest |
|---|---:|---|---:|
| Stage04 | 15814395310 | `4e78521148d95d61f5155efae9fdc35f780cd11a48f66deda8c571b65fdd0015` | 9/9 |
| Stage05 | 15814375331 | `fa27766d47d3ed942ec64f4089644be498902f968635871964b0bcc93cc26092` | 9/9 |
| Stage06 | 15813746157 | `f25beb6f901bcbe67cb48df5ee9c523ca881ea82f13760b67598bcb3602f581a` | 10/10 |
| Stage07 | 15813571746 | `b990ce3b37551c758856e5a3971a582f0fb2b71d7c6141e9f8ff4da2d5282556` | 13/13 |
| Stage08 | 15813836137 | `1927871c09c02ae9889667fdbbaf57349af87ee190edd2791fc47c17fffd399d` | 12/12 |
| Stage09 | 15814216820 | `3f58a37009df13bc4947b0558d9e99eb166edab6882b5e9b513a361646f4b2ee` | 20/20 |
| Stage10 | 15814285727 | `2122b8f3af16008e8099756278a7b8be2d3795a5ea03ca5b18e2cba361e1e184` | 15/15 |

All seven ZIP digests match the GitHub artifact API digests and all seven CRC checks passed. All Stage04–Stage10 artifacts identify commit `86d0c93237818728146de0de16ef4c734a692c41` and tree `5ef7855a105c871f9afe8534ab49323ec95131a7`. Stage07's manifest-file checksum also passed. The Stage09 bundle contains both the Stage08 regression and Stage09 Native evidence; both compile/native/oracle exit triplets are zero.

## Canonical regression gates

The push run `47276631194` completed 12/12 jobs successfully, including Stage04–Stage10 and the Scroll/Stir, year-neighbor, month-endpoint, full-date and cache-sequence QA jobs.

The separate Canonical Names Lock run [47276631166](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47276631166) completed successfully. All eight required non-legacy gates passed: native compile, verify, full-test entrypoint gate, ordinal correction, canonical full-year, independent Seal32 full unrank, cache structure and Patch01 Native.

The eight failed jobs were explicitly legacy diagnostic-only jobs: expanded-real-date, normative-real-date, calculation-context, cache-reset, actual-weave-differential, boundary-neighbor, mixed-cache and actual45-full-year. Two other legacy diagnostics succeeded (Python external date diff and actual45 census); first-divergence diagnostic was skipped. These are not canonical acceptance gates and are not represented as passes.

Ten canonical artifacts were independently downloaded; all ZIP SHA256 values matched the GitHub API digests and all CRC checks passed. Internal checks: ordinal `SHA256SUMS` 13/13; Patch01 `SHA256SUMS` 6/6. The reverse-endpoint artifact-hash receipt validates 9/9 data entries but includes one self-reference to the receipt itself, which cannot be self-verified; this diagnostic limitation is recorded, not hidden. The canonical full-year report deliberately sets `source_bytes_verified=false` and `full_stage1_accepted=false`; the independent QA comparison itself passed 4,399/4,399 month IDs, 21,995/21,995 fields, 17,596/17,596 ranks and the count check. This is not Stage01 full acceptance.

## Boundary and next stage

Stage10 is accepted as an observation only. Stage11 is PATCH05: add the specified `8-k` near-first accessor/translation while retaining the reversed physical array and the legacy storage history. The original project rules require one stage per response; no Stage11 implementation is included in this Stage10 acceptance commit.

No main-branch change, merge, pull request merge, publication or release was performed.
