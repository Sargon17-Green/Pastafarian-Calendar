# Stage24 Discovery12 bounded Native observation acceptance

Date: 2026-12-11.

Accepted scope: the legacy fixed numeric-ID successor observation against the captured DROP_46 order only. This is not Patch12, a corrected circular successor implementation, or full Stage01 acceptance.

## Exact tested identity

- Branch: Fortran+English
- Tested commit: f6a6f8ccd9ef9ba968b8e5eea0b20d46dab4cc4e
- Tested tree: b6d32042f75d12403c29277256da1631a70e7ccb
- Tested parent: 0aec202618fdb18bc700036817f4db21eec859c5
- Main push run: 48754787042; Stage24 job: 149894376699 (success).
- Artifact: 16510100391; 22617 bytes; SHA256: 68035c2b1c3cd5167321cf4a9fc6fa58e10ad4140c1338b5ce7c0bce9db6eec3.

The continuation journal records independent ZIP CRC 28/28, manifest 27/27, embedded commit/tree/parent/ref identity, exact 12-path inventory, and independent Python replay of Native stdout. This acceptance turn reconfirmed the completed push runs, job conclusions, artifact API metadata and upload log; it did not repeat the archived byte-level checks.

## Bounded results

GNU Fortran 13.3.0; both compile exits, oracle self-test, Native and independent Fortran comparison exits zero; all stderr empty. Native stdout 5048 lines: 720 permutations, 4320 queries, 3456 expected divergences, 864 matches, seven rejection controls. Oracle self-test 9/9. Independent Python replay confirmed all lexicographic permutations and exact query outputs. Native elapsed 0.01 s, maximum RSS 2540 KiB; timeout 60 s, virtual-memory cap 512 MiB.

## Regressions and limitations

Main run 48754787042: 25 successes, one intentional Stage13 skip. Canonical Names Lock run 48754786771: eight required jobs successful; eight legacy diagnostic failures, two successes, one skip, non-gating.
Full-date job 149879764949: 36/36 cases, 180/180 fields; source_bytes_verified=false. Artifact 16507741676 SHA256 03bad7f10e6b32dbce2120fc6fa427eb542a25bee764eba0ff877ff625f084d8.
Cache job 149887138672: 48/48 calls, 240/240 fields. Artifact 16510845003 SHA256 0a60b5825bc0ab5c6678b7c127636b31dd7445972b084b873f30b6d6d18847c5.
Stage22 and Stage23 accepted-source skip jobs succeeded. Seal32 internal self-reference inventory mismatch remains disclosed and non-gating. Full Stage01 remains NOT_ACCEPTED.

## Lifecycle

ACCEPTED_NATIVE_OBSERVATION at the exact tested commit only. The acceptance successor must preserve the tested implementation, dependencies, test, independent oracle and contract; its preflight must pin this acceptance blob, prove ancestry and verify unchanged tested files, then skip Stage24 Native. Automatic successor regression CI must be adjudicated separately. Recover the original Patch12 specification before Stage25. No manual dispatch, main change, merge or release.
