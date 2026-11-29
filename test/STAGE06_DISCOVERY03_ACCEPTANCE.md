# Stage 6 Discovery03 acceptance — 2026-11-29
PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH
Tested commit: 655e743cca692757ed0114e204544892aa019ecc
Tested tree: a403c7624a358a146af866afb78dc75cbf4c5f28
Contract: test/STAGE06_DISCOVERY03_IMPLEMENTATION.md; original 06-implementation-prompt.md, Patch03 semantics (lines 670–680 and 3473–3487).
Decision: ACCEPTED_NATIVE_OBSERVATION, Stage 6 only. This documentation-only acceptance records the tested SHA; Patch03 is not implemented or accepted here. Stage01 is not accepted by these bounded regression gates.

## Stage05 and Stage06 Native evidence
Automatic push run 46240222965 completed success with all 8/8 jobs successful. Exact branch ref and checkout SHA 655e743cca692757ed0114e204544892aa019ecc are confirmed in the run/job logs.
- Stage05 Native: job 141275113453, artifact 15301787537, GNU Fortran 13.3.0, compile exit 0, native exit 0, empty native stderr. Summary: 17 cases, 9 corrected, 8 preserved, 8 pairs, 2 isolation checks, metrics pass. ZIP SHA256 bc58fb90c2bc00d05cdee96151c65eb1d4f60364cc227b2983428af212634025; downloaded, ZIP CRC clean, all 9 manifest entries rehashed successfully.
- Stage06 Native: job 141275113502, artifact 15300944633, GNU Fortran 13.3.0, compile exit 0, native exit 0, empty native stderr. Summary: 20 cases, 13 mismatches and 7 coincidental matches against inclusive distance, 17 mismatches against chronological distance, 2 context-isolation checks, metrics pass. ZIP SHA256 aa6d8645f48f4dd64499d1703177ccd18e0f2b6cf51b905e9129a85acb773648; downloaded, ZIP CRC clean, all 10 manifest entries rehashed successfully. The artifact contains the exact Patch02 foundation-scar block.
- Stage06 test source independently checks literal day/tag/raw/chronological/inclusive observations, context reuse/isolation, one legacy distance call per invocation, phase/trace, 46 bootstrap dispatch calls, 46 validation calls, and zero wrapped errors. Independent Python replay of all 20 Native output rows using F=-15055671 and the original piecewise day-tag formula passed 20/20 and reproduced the 13/7/17 census.
- Stage04 Native predecessor: job 141275113532 completed success on the same SHA.

## Canonical regression evidence
Run 46240222965: 8/8 jobs completed success, including Stage04/05/06, canonical Scroll/Stir, 2 year-neighbor cases (10/10 fields), 8 month endpoints (40/40 fields), 36 full-date differential cases (180/180 fields), and 48 cache-sequence calls (240/240 fields).
Run 46240222926: run conclusion success. All 8 non-legacy canonical jobs succeeded. The 8 failed jobs are explicitly named LEGACY diagnostic only and use pinned Python fixtures; one further job was skipped. These failures remain disclosed and are not reclassified as canonical passes or Stage06 failures.
Canonical QA results: full test gate 58/58 assertions; cache structure 215 assertions, zero failures; canonical full-year 4,399/4,399 month IDs, 21,995/21,995 fields and 17,596/17,596 rank IDs; reverse-endpoint full unrank 4,399/4,399 month IDs and 5/5 Foundation fields. Each bounded report explicitly says it is not full Stage01 acceptance.
Downloaded canonical regression ZIPs, independently SHA256-checked against the upload digests, and passed ZIP CRC:
- 15301916960 Scroll/Stir: d809abd0e63805a6c50d6341d868ad69d79d5a7efb77b7fc8b6f6009573139a7
- 15301364063 full-date differential: 292dab1b2f84c399b1627c54b2bd4fcc751180759e3afc509c1e5ba8529700f5
- 15302930953 cache sequence: 7c954aab1d2d905bd02a918b191fef4ec3d60d29a6604e41e012ba1b786dc16c
- 15301877259 cache structure: 02488bd2d24f3871cd5b8ffc4f7b5938a65af9a0740c00abd8f9b97bb1ecbf3e
- 15301374235 canonical full year: 27bf1d7d2f528902bd878c7aff42488eca59765bc8320e9e06ff94fb9364ca6c
- 15301936437 reverse-endpoint full unrank: d1623ed1b24344ea843b8b55ab3e3b016bc2d06bef1562bf867feb3fe40b5073

No manual dispatch, rerun, or duplicate run was issued. No merge, main-branch change, or release. No Patch03 source change is included in this acceptance record.
