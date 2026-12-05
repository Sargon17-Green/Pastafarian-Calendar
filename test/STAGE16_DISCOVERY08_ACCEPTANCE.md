# Stage16 Discovery08 acceptance — 2026-12-05

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH

Verdict: **ACCEPTED_NATIVE_OBSERVATION**. This accepts only the bounded observation of the legacy rank-offset behavior specified by the Stage16 Discovery08 contract. It does not implement Patch08, accept the complete visible-drop recurrence, or accept full Stage01.

## Tested source and prerequisites

- Tested commit: `e13e3d42e60e2406613623dd1ef8fa527f315feb`
- Tree: `49414a6ebc70d3bceaaea552ee0b6def52d3a782`
- Parent: `d993e6ef526b84230b2e1da495fa4555dd934db3`
- Ref: `refs/heads/Fortran+English`
- Accepted Stage15 prerequisite: `62db3afa469f23e0dca74cc7f84675d9b9742389`, recorded as `ACCEPTED_NATIVE_PATCH`.
- Accepted Stage14 prerequisite: `b6867159a346884eb906f665a6f0f3c1be4c8cd6`, bounded Discovery07 observation.
- The Stage16 preflight verified the exact Stage15 acceptance-document blob and unchanged Stage15 source/contract/test/oracle, plus the accepted Stage14 and Stage13 prerequisite pins.

## Stage15 regression on the Stage16 tested HEAD

Main push run `47529006182`; job `145703820293` (`stage15-patch07 / stage15-patch07-native`) completed/success on the exact tested HEAD.

- Compile, Native and independent oracle exits: **0 / 0 / 0**
- Oracle self-test: **12/12**
- Sentinel: **1/1**
- Real grinds: **11/11**
- Exact ordered rows: **11/11**
- Native stderr: empty
- Artifact ID: `15936847243`
- Artifact SHA-256: `ddf4af803c1a40ee57b05920ddcf087c63f4ba81623962625c13f9353ce0ac4a`
- Independently downloaded archive: API/upload digest match, ZIP CRC PASS, manifest **15/15**, embedded source commit/tree/parent/ref exact.

## Stage16 Native evidence

Main push run `47529006182`; job `145703944738` (`stage16-discovery08 / stage16-discovery08-native`) completed/success. All nine job steps completed/success, including exact-source/prerequisite verification, GNU Fortran installation, checked compilation, bounded Native execution, independent oracle, manifest and artifact upload.

- Compiler: GNU Fortran **13.3.0**
- BigInt compile exit: **0**
- Discovery08 module compile exit: **0**
- Native probe compile exit: **0**
- Native exit: **0**
- Independent oracle exit: **0**
- Oracle self-test: **10/10**
- Exact legacy observation: **720/720** expected divergences
- Signed/arbitrary-precision edge cases: **8/8**
- Rank bounds: **2/2**
- Native stderr: empty
- Native resource: 0.00 seconds, MAXRSS 2,684 KiB
- Oracle resource: 0.02 seconds, MAXRSS 12,220 KiB

The Native output contains the 720 ordered values, eight signed/large-integer edge rows, `LEGACY_RANK_BOUNDS=PASS` and the completion marker. The independent Python oracle builds its own 720-permutation lexicographic table and does not import or parse Fortran source.

## Stage16 artifact

- Artifact ID: `15936487429`
- Name: `fortran-stage16-discovery08-native-e13e3d42e60e2406613623dd1ef8fa527f315feb.zip`
- Size: **9,868 bytes**
- GitHub upload/API digest and independently downloaded archive SHA-256: `abee2b0f23127d0754d023c2e4a8d4b54cca60c635fef7eb46d58f9310957bf3`
- ZIP CRC: **PASS**
- Manifest: **20/20**, independently verified
- Embedded source commit, tree, parent and ref exactly match the tested source.

## Canonical Names Lock regression

Canonical push run `47529006159` targets the same branch and exact tested SHA. All **8/8 required jobs** completed/success, and each required job log pins the exact checkout SHA:

| Required job | Job ID | Result |
|---|---:|---|
| verify | 145701802847 | success |
| native-compile | 145701802823 | success |
| patch01-native | 145701802853 | success |
| stage01-gate-cache-structure | 145701802941 | success |
| stage01-full-test-gate | 145701802919 | success |
| canonical-ordinal-correction | 145701802912 | success |
| stage01-canonical-full-year | 145701802939 | success |
| independent-seal32-full-unrank | 145701802923 | success |

Supplementary required-job outputs: cache structure **215 assertions**; entrypoint gate **58/58** (entrypoint only, not full Stage01); full-year **4,399/4,399 month IDs, 21,995/21,995 fields and 17,596/17,596 rank IDs**; reverse endpoint brute comparison PASS.

Five relevant canonical artifacts were independently downloaded. Their ZIP SHA-256 values matched the GitHub API/upload digests and all ZIP CRC checks passed:

| Artifact | ID | SHA-256 |
|---|---:|---|
| Patch01 Native | 15936796081 | `d4d7edbf42b847c922f53401573cc8ad03abcab7ba5c9505472dd7d182b7f847` |
| Cache structure | 15936661810 | `88f185bb73555a0bafc2f8ef6be8d96cabdc6d403335274d54c950a8fbad3232` |
| Ordinal correction | 15936766376 | `7916701ce41fdc32ac6c1b2339ff0f69d427ccf03cf568405097d40c76f3f04f` |
| Canonical full year | 15936084731 | `ccf18840a3643a4f812610053ab3b48fb700c74a32b4105284300787873830e2` |
| Seal32 reverse endpoint | 15936009408 | `4a06c88f1b08031c2182a74890daa5edbf4306d3796b10573ec06ffbb2707e23` |

These five regression artifacts do not contain internal manifests; their ZIP CRCs and API digests were verified, and the relevant job logs pin the tested SHA. The canonical run was still `in_progress` at the acceptance snapshot only because a LEGACY diagnostic-only job remained in progress. At that snapshot, seven LEGACY diagnostics had failed, two had succeeded, one was in progress and one was skipped. None is one of the eight required canonical gates.

## Main-chain regression and non-claims

- Stage04–Stage12 plus Stage14 Native regression jobs: **10/10 completed/success**.
- Stage13: skipped by its exact-SHA guard, as intended.
- Stage15 regression: completed/success as recorded above.
- Stage16 Native job: completed/success as recorded above.
- The main run remained `in_progress` at the snapshot because independent full-date differential job `145702052974` was still running. That job is not a prerequisite in the Stage16 contract or Stage16 Native job dependency graph; no result is claimed for it.
- Full Stage01 remains **NOT ACCEPTED**.
- The measured legacy interpretation is the minimal one derived in the Discovery08 contract from Patch08's explicit correction formula: legacy rank `v mod 720`, normative rank `(v - 1) mod 720`. The contract explicitly labels this as a derived measurable interpretation, not proof of a separately observed historical call-site execution.
- No Patch08 implementation, merge, main-branch update or release is included in this acceptance.
