# Stage22 Discovery11 — bounded Native observation acceptance

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH
Status: ACCEPTED_NATIVE_OBSERVATION
Adjudication date: 2026-12-10

## Exact tested source

- Branch: refs/heads/Fortran+English
- Commit: 84bd288a3caede29eed9ea0e5504f5d7ce4ccccc
- Tree: 2af8bf433f3bc8b6979fc5a9d706e3793280c40d
- Parent: b429ba63b2e5ea173e3f7f5b9395df83df8a67d6
- Scope: isolated shared order-memory reconstruction, not the complete sauce recurrence or Patch11.
- Contract: test/STAGE22_DISCOVERY11_CONTRACT.md, blob e3e6afab06d6b8f70cf48c39be0cf54033eb2f58.
- The contract references the original implementation prompt; its original source bytes were not independently reread in this adjudication.

## Native and independent oracle

- Automatic push run 48408510888, job 148701301314, completed/success.
- Artifact 16339419286, 5985 bytes, SHA256 4ffd6859e89a47414895b19e7bfee8c0653478ea5f459d161aae35b687b9cacf.
- Independently downloaded ZIP digest matches GitHub API and upload log; CRC 25/25, internal manifest 24/24; embedded commit/tree/parent/ref exact.
- GNU Fortran 13.3.0; compile, self-test, Native and oracle exits all zero; Native stderr empty.
- Compile 1.33 s / 26988 KiB; Native 0.02 s / 2472 KiB; oracle 0.02 s / 12376 KiB.
- Two fixtures each performed 46 drop writes and 12 post-stir writes, 58 total; final source STIR_12.
- Query divergences exactly fixture 1 IDs 4,5,6 and fixture 2 IDs 1,2,3; remaining six queries matched. All six rejection controls preserved state. Native output 25 lines, independent oracle exact; oracle self-test 11/11.
- Expected RED is semantic evidence, not process failure.

## Regression scope

Previous main push run 48253787264 completed/success (22 success, one skipped); independent full-date 36/36 cases and 180/180 fields, cache sequence 48/48 calls and 240/240 fields. Downloaded artifacts 16261137418 and 16261744654 passed SHA256/API and CRC (10/10, 6/6).
Current main run 48408510888 completed/success (23 success, one skipped); Stage16–Stage21 jobs succeeded. Current full-date and cache sequence artifacts 16338087090 and 16339207179 independently passed SHA256/API and CRC (10/10, 6/6). Both differential gates have the same counts; cache JSON pins exact tested commit. Full-date JSON explicitly marks source_bytes_verified=false and full_stage1_accepted=false.
Canonical Names Lock run 48408510842 completed/success, eight required jobs successful; eight LEGACY diagnostic failures are non-gating.
No independent rerun or manual dispatch. No claim of full Stage01 acceptance, full recurrence, Patch11, main, merge or release. Stage23 requires the verified Patch11 specification and accepted-state regression.

