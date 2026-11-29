# Canonical Stage07 PATCH03 Acceptance

PROJECT_ID=PC-BRANCH-SQL-TAMIL
BRANCH=SQL+தமிழ்
STATUS=ACCEPTED
STAGE=7
KIND=PATCH
PATCH=03
TESTED_SHA=a52d7508be597523452f512b4116f3b5e333bc35
ACCEPTED_PARENT_SHA=b215ed1784f6ed6f9d99b87aa119802d7e6df617
FINAL_TEST_RUN=46315620044
FINAL_TEST_JOB=141511717802
FINAL_STAGE01_NATIVE_RUN=46315620049
FINAL_STAGE01_NATIVE_JOB=141511717884
FINAL_NAMES_LOCK_RUN=46315620038
FINAL_NAMES_LOCK_JOB=141511717523

## Implementation

Only \`artifacts/stage-07/canonical-patch03/**\` and \`.github/workflows/sql-tamil-canonical-patch03.yml\` changed in the implementation series. Production files \`sql/00–27\`, normative reference SQL, protected branches, main, release and tags were not changed.

- Added \`distance_patch(c,t)\`: materialize \`old_distance(c,t)\` once; compute \`abs(t-c)\`; if the legacy value differs, substitute the chronological value; return the resolved value plus one.
- Re-routed public \`distance(c,t)\` through \`distance_patch\`.
- Kept \`old_distance\` and \`distance_legacy_handler\` unchanged for auditability.
- Preserved the historical Stage06 RED evidence and all eight previously accepted function definitions.
- Added 16 exact-integer test cases, an independent normative oracle, seven invalid-domain cases, route/scope checks and bootstrap/isolation gates.

## Final CI and Native evidence

### Stage07 isolated CI

Run 46315620044, job 141511717802: completed / SUCCESS on exact checkout SHA \`a52d7508be597523452f512b4116f3b5e333bc35\`.

- \`REFERENCE_EXIT=0\`; \`CANDIDATE_EXIT=0\`.
- PostgreSQL and psql 17.12; isolated reference and candidate databases; 2 CPU / 2 GiB; network disabled.
- Scope check PASS; 29/29 Git blob locks and 29-line source SHA256 manifest.
- Reference: ordinary 52/52; saved-sum 7/7; heavy reference 3/3; independent oracles 4/4, 12/12, 9/9, 4/4, 12/12, PATCH03 16/16; invalid-domain oracle 7/7.
- Candidate: PATCH01 12/12; DISCOVERY02 expected RED 5 + 4 controls; PATCH02 9 + 4 GREEN; DISCOVERY03 expected RED 9/12 + 3 controls; DISCOVERY03 invalid 7/7; PATCH03 16/16; PATCH03 invalid 7/7; unchanged previous functions 8/8; route/scope PASS; bootstrap compatibility PASS; production isolation 4/4.

Artifact ID 15331678476, name \`canonical-patch03-46315620044\`, size 8,280 bytes. SHA256 \`9eec5ebb85d12e5e23f3adc224aebbb98245ea2d9e5df200d686b17a5f802ce4\` matches the GitHub artifact digest. ZIP CRC/integrity check passed for all 15 entries; internal artifact SHA256 manifest passed 14/14; all 29 source locks and source manifest entries were checked. Artifact URL: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46315620044/artifacts/15331678476

### Stage01 Native

Run 46315620049, job 141511717884: completed / SUCCESS on the same tested SHA.

- PostgreSQL/psql 17.12.
- Ordinary reference 52/52; saved-sum 7/7; heavy reference 3/3; production isolation 4/4.

Artifact ID 15331703508, size 1,391 bytes, SHA256 \`1553007fa93fe3941017c8148ea1229562af1463b183768d2430c4552b1953e2\`; ZIP integrity passed, 3/3 entries. Artifact URL: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46315620049/artifacts/15331703508

### Names Lock

Run 46315620038, job 141511717523: completed / SUCCESS on the same tested SHA.

## Failed attempts and corrections retained

1. Run 46315077796 / job 141510021813 failed before database creation because the initial workflow contained placeholder source-lock hashes and escaped GitHub expression markers. This was a workflow harness defect; no SQL gate ran.
2. Run 46315202258 / job 141510419364 had \`CANDIDATE_EXIT=0\` and all candidate gates passed, including PATCH03 16/16. The reference step failed only because its invalid-domain oracle incorrectly expected the normative \`day_count\` function to return NULL for invalid inputs. The normative function does not define that behavior. The oracle was corrected to validate the invalid input domain independently, without making a false claim about the normative function.
3. Final run 46315620044 on the corrected oracle and exact final tested SHA completed with both reference and candidate exits zero.

## Scope boundary

Stage07 PATCH03 is accepted. No Stage08 implementation, Stage08 workflow, Stage08 tests, main update, merge, reset, release or tag was performed. \`DEVELOPMENT_STAGE.md\` retains CURRENT_STAGE=7 and records LAST_COMPLETED_STAGE=7 / EXPECTED_GREEN; it does not advance to Stage08.
