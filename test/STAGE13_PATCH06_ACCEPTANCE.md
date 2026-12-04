# Stage13 Patch06 acceptance — 2026-12-04

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH

Verdict: ACCEPTED_NATIVE_PATCH, bounded contract only. This acceptance covers the Stage13 Patch06 hidden-history routing contract. It does not claim the complete visible-drop recurrence, full Stage01 acceptance, Stage14 behavior, or any later stage.

## Tested source and prerequisite

- Tested commit: `81f32e63f120fc8846c2b31d1a0586645aff7bf4`
- Tree: `799057136efa4989f5e941d4a50fdef54a6dba02`
- Parent: `b84f2b95a28a69e4080573c61c04560c851adc37`
- Ref: `refs/heads/Fortran+English`
- Accepted prerequisite: Stage12 Discovery06 at tested SHA `f43df135cc1ed7fbab1d9e35d469465a279e423b`, with its acceptance record at the parent commit above.
- Comparison from the accepted Stage12 record to the Stage13 implementation is exactly one commit ahead and zero behind.

## Accepted contract

For a 46-element visible BigInt dropStore, seven-element legacyHidden array in its existing physical farthest-to-nearest order, day i in 1..46, and back in {1,3,7}, define slot=i-back.

- For slot >= 1, return legacyPrior(dropStore,i,back) unchanged.
- For slot <= 0, compute hiddenK=1-slot and return hiddenByNearness(legacyHidden,hiddenK).
- hiddenByNearness remains the sole near-first translator and retains its existing legacyHidden(8-k) mapping; the physical array is not reversed or rewritten.
- Reject i outside 1..46, back outside {1,3,7}, and dropStore sizes other than 46.

The acceptance is limited to this routing behavior. It does not accept or alter the visible-drop recurrence, Discovery05 storage, Stage12 raw observation, or Stage14.

## Stage13 Native evidence

Push workflow run `47413276779` completed/success. Reusable job `145324197031` (stage13-patch06 / stage13-patch06-native) completed/success on the exact tested SHA and branch. Its log records the exact checkout, the Stage12 prerequisite, bounded compilation, oracle execution, manifest verification, and artifact upload.

Artifact:
- ID: `15882928285`
- Name: `fortran-stage13-patch06-native-81f32e63f120fc8846c2b31d1a0586645aff7bf4.zip`
- Size: 8,661 bytes
- GitHub API digest and upload-log digest: `6284dd33c017e86831d00e73a8791636b7440472c21824f46ed711f499da3772`

The archive was independently downloaded. Its SHA-256 matches the API and upload log; ZIP CRC is PASS; all 27/27 manifest entries were independently verified. source-commit, source-tree, source-parent and source-ref inside the archive match the tested commit/tree/parent/ref.

GNU Fortran 13.3.0:
- Compile exit 0; compile log empty.
- Native exit 0; stderr empty; 421 ordered stdout lines.
- Independent oracle exit 0.
- Oracle self-test: 414/414; visible 381/381; hidden 33/33; all seven hidden slots covered.
- Native comparison: 414/414 exact ordered records; repeat 138/138; input isolation 3/3; invalid controls 4/4.
- The four invalid controls each exited 1 with the exact expected diagnostic and no unexpected return.
- Resource record: 0.06 seconds, peak RSS 12,968 KiB; workflow bounds were 3 seconds per process, 30 seconds aggregate and 1 GiB address space.

## Required canonical and Native regressions

Canonical Names Lock run `47413276665` completed/success on the same tested SHA. All 8/8 required jobs completed/success:
- native-compile
- verify
- canonical-ordinal-correction
- independent-seal32-full-unrank
- stage01-full-test-gate
- stage01-canonical-full-year
- patch01-native
- stage01-gate-cache-structure

The canonical run also contains ten explicitly labelled LEGACY diagnostic-only jobs: eight failed and two succeeded; these are not canonical gates and are not represented as PASS. The optional first-divergence diagnostic was skipped. The original Stage01 full-mode gate was 58/58, explicitly entrypoint-only and not full Stage01 acceptance.

Push run `47413276779` completed/success with all Stage04–Stage13 Native jobs 10/10 completed/success. Each stage job log checks out the exact tested SHA; GitHub artifact metadata records the same head SHA and branch.

| Stage | Job ID | Artifact ID | ZIP bytes | SHA-256 |
|---|---:|---:|---:|---|
| 04 Discovery02 | 145322196757 | 15880644937 | 2,807 | d0eeab9ef1aeb6d17dce8bb98720331c35dc37f3d190d8885bbe1c1bc1227a51 |
| 05 Patch02 | 145322196456 | 15883485691 | 2,817 | 2f70893a179df1678a41812d297228c9cebe17f028085faf0a79b842f41a3ced |
| 06 Discovery03 | 145322196578 | 15882198580 | 3,136 | 1b25d467012a775cb8663040b97e97c4c9ee34f2d130905eb3148c36ee70d1e3 |
| 07 Patch03 | 145322383949 | 15881334630 | 4,365 | 37f4f37064fef3427f037b4b5bf8e4a271930f166a76fe7a373f0bd84a2e6a95 |
| 08 Discovery04 | 145322667378 | 15881549678 | 14,939 | f44e1026c9e8831646aefb3f2751e904f9bc36c845d7937d7aa0c843c08ed3ab |
| 09 Patch04 | 145323307611 | 15881989454 | 24,927 | 9d09605b8330a8ee17bddafccf572849acc819944fd1a6757cd7621e6b61cbfb |
| 10 Discovery05 | 145323547345 | 15882294040 | 6,200 | 66afe2baa0679988fc2c0e1a86ee6519b9ada0f892cdd185796b13ae885bf865 |
| 11 Patch05 | 145323877239 | 15883283171 | 6,455 | 9c2dd9786e7e3f0bf5dd83e6d3a23a3d4496b7c85ef57471a79046424dfe5d92 |
| 12 Discovery06 | 145324017517 | 15883303223 | 23,252 | 8769fee1118ddddc9fa15348f6b8a4176d155ab27ad7282540c759d2488e90ae |
| 13 Patch06 | 145324197031 | 15882928285 | 8,661 | 6284dd33c017e86831d00e73a8791636b7440472c21824f46ed711f499da3772 |

The table records GitHub API artifact digests, which match the corresponding upload-log digests. The Stage13 and full-date archives were additionally downloaded and independently checked as described here.

## Independent Hebrew Scroll QA

- Canonical Scroll stir job `145322196763`: 5/5 cases and 30/30 exact bowls; foundation year, cutlet, month, month-name and small-weaving diagnostics passed.
- Full-date differential job `145322621764`: completed/success; 36/36 cases and 180/180 exact fields across wide (9), boundary (9), and legacy-offset-zero (18) suites.
- Full-date artifact `15884037584`, 9,381 bytes, SHA-256 `c9b40b135b545e2547f2ea8372d9ac8eac473c0f65c370cf5c1689f328eb7028`. It was independently downloaded; SHA-256 matches GitHub API and upload log; ZIP CRC PASS; 10 members.
- The full-date JSON explicitly reports `full_stage1_accepted=false` and `source_bytes_verified=false`. Accordingly, this is recorded only as bounded independent differential QA, not as proof of raw-source-byte verification or full Stage01 acceptance.
- Same-process cache sequence job `145334682951`: completed/success; 2/2 modes, 48/48 calls and 240/240 exact fields. Artifact `15886440062`, API/upload-log SHA-256 `c66e15007d460351a7bcab68dfdec6966baccda274e0b3f29b2eb246a23ebaa0`.

## Scope and disposition

No manual dispatch or rerun was issued. No source or workflow code was changed in this acceptance record; this is documentation-only. No main update, merge, release, Stage14 implementation, or later-stage work is included. Stage13 is accepted only for the bounded Patch06 routing contract above.
