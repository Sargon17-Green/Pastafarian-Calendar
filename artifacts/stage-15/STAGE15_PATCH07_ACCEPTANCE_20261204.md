# Stage15 PATCH07 — Acceptance Report

## Decision

Stage15 / PATCH07 is accepted as ACCEPTED_GREEN on the basis of the isolated CI and independently rechecked original evidence. This acceptance applies to the isolated implementation and project gates; it does not authorize production changes, merge, main, or release.

## SHA and CI

- Branch: SQL+தமிழ்
- Tested HEAD: 0efd7987d0a4d41d5b84c3b45e320f414a4d31cf
- Stage15 run: 47413018838
- Stage15 job: 145321284663
- Job conclusion: success; all job steps completed successfully.
- PostgreSQL and psql: 17.12
- Reference exit: 0
- Candidate exit: 0
- Resource envelope: Docker network none, 2 CPU, 2 GiB RAM; 900s timeout per lane and statement_timeout 600000ms.
- Acceptance marker: PATCH07_GREEN_GATES=PASS.

## PATCH07 gates

- Grind rows including sentinel at index 0: 12/12.
- Real normative rows at indices 1..11: 11/11.
- Two independent fixture traces: 22/22 values and row mappings.
- Four real cases: 4/4 match both the production control and archived normative values.
- Repeated invocation: 4/4 exact.
- Index boundaries, NULL, stones bounds and invalid domains: PASS.
- Exactly three new SQL functions; all three are IMMUTABLE and STRICT.
- Route scope: PASS; the new route does not call the oracle.
- All prior function definitions remained unchanged.
- Production isolation: 4/4.

## Stage14 preservation

The historical Stage14 EXPECTED RED remains RED and is not retroactively described as PASS:
- Legacy row route: 11 rows, matching the shifted lane, with one terminal NULL.
- Legacy trace: 22 rows, matching the shifted lane, with two terminal NULL values.
- Legacy real first-drop route: 4/4 NULL.
- Stage14 functions and original artifacts were not changed.

## Earlier-stage regression

The workflow checked the Stage01–14 gates on the same checkout SHA. All required markers in reference and candidate were present; the verification step completed successfully. All four isolation tests passed.

## Original evidence and hashes

Stage15 artifact:
- ID: 15883207753
- Name: sql-tamil-canonical-patch07-47413018838
- Size: 49,873 bytes
- SHA-256: 7ced5d98dd6d2117f242db2e0d071af6dc2343d9ecac7ecc80ab8421b6169f83
- The downloaded ZIP SHA-256 matches the workflow log and artifact metadata.
- ZIP CRC: 30/30.
- Internal artifact-sha256 manifest: 29/29 entries independently rehashed and matched.

Source locks:
- Prior source Git locks: 43.
- Stage14 source locks: 3.
- Stage15 source locks: 5.
- Total exact Git blob locks: 51.
- source-sha256.txt contains 123 entries. Source files themselves are not bundled in the ZIP, so those 123 source hashes were recorded by the workflow and were not all independently recomputed from the ZIP. The 51 Git blob locks were checked against the exact commit in the successful lock step.

## Stage1 Native and canonical names

Stage1 Native PostgreSQL 17.12:
- Run 47413018746; job 145321284238; completed success.
- Exact checkout SHA: 0efd7987d0a4d41d5b84c3b45e320f414a4d31cf.
- Reference assertions: 52 + 7 + 3; isolation: 4/4.
- Artifact ID: 15883211012; size: 1,388 bytes.
- SHA-256: 7d94e2fdb41453d7793c272323fe0ed7d6e4f619ab5bfa9d3316b6615ad44100; downloaded file matches log and metadata; CRC 3/3.

Canonical Names Lock:
- Run 47413018745; job 145321283976; completed success.
- Log confirms exact checkout SHA 0efd7987d0a4d41d5b84c3b45e320f414a4d31cf.
- No artifact was emitted.

## Pending_User_Execution cleanup

The exact Pending_User_Execution folder was listed completely: 22 direct entries, no next-page token. None matched PC-BRANCH-SQL-TAMIL or the tested SHA; no replaced SQL-Tamil package was present. No files were deleted.

## Scope and next stage

Only isolated Stage15 PATCH07 artifacts, its workflow and DEVELOPMENT_STAGE were changed. No production source, Stage14 history, protected branch, main, merge or release was changed. Stage15 is accepted; Stage16 / DISCOVERY08 is the next pointer only and has not been implemented or dispatched.
