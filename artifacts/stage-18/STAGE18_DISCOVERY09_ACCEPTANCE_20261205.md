# Stage18 / DISCOVERY09 — acceptance (2026-12-05)

Disposition: **ACCEPTED_EXPECTED_RED** for the isolated canonical overlay only. This accepts the defect characterization; it is not a production-route fix, integration, merge, or release. Stage19 / PATCH09 is eligible.

## Tested source and execution

- Project: PC-BRANCH-SQL-TAMIL
- Branch: SQL+தமிழ்
- Exact tested checkout SHA: 89f2e3aef17a95c7250dff01676430c4112055e5
- PostgreSQL and psql: 17.12
- CI run 47507697662 / job 145635641977: completed success; all workflow steps succeeded.
- Reference exit: 0. Candidate exit: 0.
- Artifact 15927925433, 235380 bytes, SHA-256 8a917ba0b51b32aaa759ff7da6da3c78aeaf8e8e864ac89dcd4a850dfc8ad706. The digest matches GitHub artifact metadata and upload log. ZIP CRC 49/49; internal SHA-256 manifest 48/48; source SHA-256 entries 155; Stage18 source Git locks 7; changed-path inventory 18.
- The artifact was downloaded and independently audited. Its four Stage18 CSV files contain 720 expected/actual synthetic rows and 184 expected/actual real rows; all row keys and arrays were checked.

## Independent oracle and differential result

The oracle ran in the separate baseline_ref database under the independent test namespace, not in candidate_prod. It generated all 720 lexicographic permutations and reconstructed the 184 frozen real drops from the four Stage10 cases using the normative bowl_round state transition.

| Gate | Result |
|---|---:|
| Synthetic order match | 720/720 |
| Synthetic fixed-route match | 720/720 |
| Synthetic position-ID RED | 714/720 |
| First synthetic divergence | rank 7 |
| Synthetic numeric RED | 714/720 |
| Real order match | 184/184 |
| Real fixed-route match | 184/184 |
| Real position-ID RED | 184/184 |
| Real numeric RED | 184/184 |

The candidate deliberately exposes the defect: it computes the PATCH08 order correctly, but reads physical bowl IDs 1–3 rather than the bowl IDs at the first three order positions. The six lexicographic permutations whose first three positions remain 1,2,3 are the only synthetic non-RED position cases; the first divergence is rank 7. Independent row-level CSV analysis reproduced every count above and confirmed candidate pours equal the fixed-pour oracle while differing from normative pours in 714 synthetic and 184 real rows.

## Candidate scope and regression gates

- Stage01–17 regressions passed; Stage17 / PATCH08 remained GREEN.
- Stage18 added exactly one function.
- Previous production-namespace function definitions remained unchanged.
- The new function is SQL, IMMUTABLE and STRICT.
- Production route scope and isolation checks passed.
- PATCH09 and PATCH10 functions/objects remain absent.
- Repeated invocation exactness passed after the test harness was corrected.
- No production SQL files were changed.

Stage18 source blob locks:
- CONTRACT.md: 00007381e3a902938e0825a0426a445b9bdc6a65
- 18_canonical_discovery09.sql: d3434f08de91103872e136b417e38de3658fa59c
- snapshot_discovery09.sql: 8b79d2e6737a1bf51b1dd0ab19b999508954e41d
- fixture_discovery09.sql: d3ec3f72c0a3b4c06eb0c921c8dc890a025f19e9
- oracle_discovery09.sql: d48b69487417a6dfa1e9240fb5645a3210488bdd
- test_discovery09.sql: aec2d2e294345049b7731ba7e565a06d2ec9bd3e
- README.md: aeb686558511b951c03d4223177107e0e5405f6c

## Separate Native and names-lock evidence

- Stage01 Native run 47507697696 / job 145635639831: completed success on the same exact SHA 89f2e3aef17a95c7250dff01676430c4112055e5. PostgreSQL 17.12; ordinary assertions 52/52, saved-sum discriminator 7/7, heavy reference assertions 3/3, production isolation 4/4. Artifact 15927945419, 1,388 bytes, SHA-256 a75101ea1f31cb496badd869431531e7401b5aa401fa0b1e22c11962ef23c22d; ZIP CRC 3/3.
- Canonical Names Lock run 47507697537 / job 145635638824: completed success on the same exact SHA.
- There was no separate Stage18 Native run. Stage18 acceptance is the isolated PostgreSQL CI/differential result above; the Stage01 Native run is supplemental and is not mislabelled as Stage18 Native.

## Diagnostic attempt and correction

The initial Stage18 attempt, run 47507411947 / job 145634744887, is retained as diagnostic evidence and is not an acceptance run. Its independent oracle exited 0 and all substantive 720/184 candidate comparisons passed, but the repeated-invocation assertion placed a set-returning function inside bool_and; PostgreSQL rejected that test query (candidate exit 3). Diagnostic artifact 15927830445 has SHA-256 dfd7c60cbbd1ef6269c89e877b6c486a003901bb45f7e64867a4be94933f9149. The test was corrected with two CROSS JOIN LATERAL calls in commit 89f2e3aef17a95c7250dff01676430c4112055e5; the corrected test was then run on that new SHA and passed. No failed test was rerun on the same SHA.

## Disposition and next stage

No main, merge, publication, or release was performed. No user-execution package was created.

NEXT: Stage19 / PATCH09 — implement an explicit mapping from the first three order positions to physical bowl IDs, then require GREEN against the same independent oracle (720 synthetic, 184 frozen real) while preserving Stage01–18 history and regressions. PATCH10 and production-route integration remain out of scope until their own stage gates.
