# Stage09 PATCH04 — acceptance evidence (2026-11-30)

PROJECT_ID: PC-BRANCH-SQL-TAMIL
Branch: `SQL+தமிழ்`

**Accepted canonical stage:** Stage09 / PATCH04. No merge, main-branch change, reset or release was performed.

Exact tested checkout: `1673cafce901b354a1a7bf9bbefef4b85681e410`; parent `0c2f3a8e86a53c1239b5fabf4fb1b85eb6815054`; accepted Stage08 source `54904075741fc7f3657559878dfc9f29bb359503`.

GitHub Actions run 46519043070 — completed/success; job 142202469870 — completed/success. PostgreSQL and psql 17.12. Network-isolated container, 2 CPU / 2 GiB; bounded 5-second candidate statement timeout, 600-second reference statement timeout, 180-second candidate process timeout, 900-second reference process timeout.

Artifact 15427245258: 19,227 bytes; raw SHA-256 `14759aaf1cdfa1ec4f20ac9c6a6222ab6f30803dc76310d456498e661ae0d7f2`; ZIP CRC 11/11; internal artifact manifest 10/10. Prior-stage Git blob locks 35/35 and PATCH04 source locks 4/4.

Reference database: `REFERENCE_EXIT=0`; ordinary Stage01 assertions 52/52; saved-sum discriminator 7/7; heavy reference assertions 3/3; independent oracles passed for DISCOVERY01 4/4, PATCH01 12/12, DISCOVERY02 9/9, PATCH02 boundary 4/4, DISCOVERY03 12/12, PATCH03 16/16 plus invalid-domain 7/7, and DISCOVERY04 normative 230/230.

Candidate database: `CANDIDATE_EXIT=0`. Prior sequence regressions passed, including the authorized DISCOVERY01 reconstructed RED pattern and PATCH01 green 12/12, DISCOVERY02 expected RED 5/control 4, PATCH02 green 9+4 and boundary/legacy guards, DISCOVERY03 expected RED 9/12/control 3, PATCH03 green 16/16, and DISCOVERY04 expected RED 45/46 rows and 224/230 fields.

PATCH04 gates all returned 1: corrected builder 46/46 rows and 230/230 numeric fields equal the independent normative fixture; the old legacy handler still matches its frozen legacy fixture 230/230 and retains the expected 45/46 row, 224/230 field divergence; seed and first-transition controls; actual legacy call on a separate clone; SQL/IMMUTABLE/STRICT contract; all prior function definitions unchanged except the intentionally rerouted builder; route/scope; repeated invocation exact; production isolation 4/4. Final marker: `PATCH04_ACCEPTANCE_GATES=PASS`.

The first two Stage09 attempts were preflight-only workflow failures (runtime source staging and then changed-path scope count); neither executed the PATCH04 algorithm. Their logs and artifacts were retained. The corrected third run above executed both databases and all gates successfully.

Stage02 DISCOVERY01 acceptance remains limited to the explicitly authorized reconstructed alternate lane; this report does not claim historical RED evidence or close the separate finite-domain/legacy-entrypoint governance items. Stage08 and Stage09 are accepted within their respective canonical contracts.

Next canonical stage: Stage10 / DISCOVERY05. The repository status file now records Stage09 as the last completed stage and the next discovery as expected-RED.
