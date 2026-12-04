# Stage12 DISCOVERY06 — Acceptance Record

- PROJECT_ID: `PC-BRANCH-SQL-TAMIL`
- Branch: `SQL+தமிழ்`
- Status: **ACCEPTED — expected RED confirmed**
- Tested HEAD: `0a525a91f80b5843e91e21790cf942f7fbaff449`
- PostgreSQL / psql: `17.12`
- Workflow: `SQL Tamil canonical Stage12 Discovery06`
- Run / job: `47307651566` / `144955653006`
- Reference exit / candidate exit: `0 / 0`
- Artifact ID: `15826439287`
- Artifact ZIP SHA-256: `81584789e84a3c8ee492bdd01f7ae57385d91407fe9115fe4a0d3da9839c3b5b`
- Internal `artifact-sha256.txt`: independently verified with `sha256sum -c`; all entries PASS.

## Discovery result

The isolated legacy resolver reads only `visible[i-back]`. For the four frozen Stage10 cases, the first visible drop has no positive visible history for its 1/3/7 lookbacks. PostgreSQL array indexing returns NULL for those zero/negative subscripts; the existing `save_value` function is STRICT, so NULL propagates through the eleven-grind chain and all subsequent visible drops.

- Full legacy-only route: **184/184 NULL**, 46 drops in each of 4 cases.
- Normative values: 184/184 non-NULL.
- Stage11 corrected control: 184/184 equal to normative.
- Current production control: 184/184 equal to normative.
- Array lengths: 46 for every case.

## Independent index oracle

- Total lookups: 138 (46 positions × back offsets 1, 3, 7).
- Legacy visible-only lookup: 11 NULL / 127 visible.
- Stage11 corrected lookup: 138/138 equal to the independent expected values.
- Positive-history preservation: 127/127.
- Nonpositive hidden mapping: 11/11; seven distinct hidden values.
- Invalid boundaries, repeated invocation, immutability/strictness, route scope, and prior-definition preservation: PASS.

The result is a genuine expected RED, not a numeric mismatch or an incorrectly accepted NULL date. The independent oracle, reference and candidate runs, and all prior Stage01–11 regression markers passed.

## CI / Native evidence

- Stage12 run `47307651566`: completed/success; reference and candidate exits 0; `DISCOVERY06_ACCEPTANCE_GATES=PASS`.
- Stage1 Native run `47307652198`, job `144955453973`: completed/success on the same tested HEAD; PostgreSQL 17.12; `ordinary_52_of_52`, `saved_sum_7_of_7`, and `isolation_4_of_4` passed.
- Stage1 Native artifact ID `15827652214`; ZIP SHA-256 `59b6c6f10b4eeae0d44497ce09921df93916cdc8d6d9d1cc8e63291f497e40a2`; independently downloaded and matched to the GitHub artifact digest.
- Canonical Names Lock run `47307651550`: completed/success.

## Attempt history and corrections

Preliminary Stage12 runs exposed test-harness defects (missing `FROM` clauses, one unqualified schema reference, and an incorrect resolver-call count). Each was corrected in a new commit. Those failed runs were not treated as the expected RED and were not counted as acceptance. Only run `47307651566` on the exact tested HEAD above establishes acceptance.

## Boundary

Stage12 is complete. Stage13/PATCH06 is now eligible: implement the canonical prior-value adapter that preserves the raw visible-only resolver for positive slots and maps nonpositive slots to hidden index `k = 1 - slot`. No Stage14 sentinel/grind-table work is included here. No main, merge, release, or publication was performed.
