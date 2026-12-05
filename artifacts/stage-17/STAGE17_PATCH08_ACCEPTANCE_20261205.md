# Stage17 / PATCH08 — acceptance (2026-12-05)

Disposition: ACCEPTED_GREEN for the isolated canonical overlay only, not production-route integration or release. Stage18 is eligible for its canonical contract, not implemented or accepted.

Tested SHA: 5ce85c2aec74428177bae1209070ab61dcda701a; branch SQL+தமிழ் matched exactly (ahead 0, behind 0).
Run 47439614069 / job 145413581795: completed success, all 11 steps. Original artifact 15897206043, 98359 bytes, SHA256 6dadf0c1f3f7d3e423ccbc260cf565b7dab57197dfcad147ca972ef936acec57 independently computed and matched upload log and metadata. CRC 44/44; complete final internal manifest 43/43. Archived checkout exact; PostgreSQL/psql 17.12; reference and candidate exits zero.

Independent audit in Python enumerated lexicographic permutations of 1..6, comparing actual and oracle to permutation[(raw-1)%720], and Stage16 expected/actual to permutation[raw] for 0..719 or NULL otherwise. All synthetic 720/720 (complete raw 1..720), frozen-real 184/184 (unique case/drop keys; raw values matched the prior normative drop and preserved legacy raw), edges 6/6. RED differs from GREEN in all 910 rows, and archived Stage16 actual agrees across all 910. Reference and candidate CSVs and archived discovery08 CSVs agree. This is independent reanalysis of archived rows, not a new Native run.

Contract and exact source blob c1f49fc12c8eafd5a1c6257873555fa85350f287 inspected: single SQL IMMUTABLE STRICT adapter, materialized regular_mod(p_drop - 1, 720)+1 then order_number-1 then legacy_permutation_unrank0_discovery08. Contract blob 986f6d15baaab4c879ac5c126f78381b2ca6100a. Archived candidate gate values for boundaries, previous definitions unchanged, new functions=1, SQL immutable strict, explicit chain, legacy RED preservation all 1; workflow regression and isolation gates passed. Source lock lists: prior 43, stage14 3, stage15 5, stage16 6, stage17 6; source SHA256 list 143 entries. Locks enforced in successful CI; unbundled source bytes were not independently rehashed. No source modification in this acceptance commit.

Stage1 exact-SHA run 47439614050/job145413581701 completed success; original archive 15895359919, 1390 bytes, SHA256 4a4da4675a7b392ab3058589f1ca32adc3f08c3ba60a74c555ee087724ef9127 raw/upload/metadata match, CRC 3/3. Archived 52 ordinary + 7 saved sum + 3 heavy + 4 isolation assertions pass, PG17.12 and exact SHA. Names lock run 47439614064/job145413581536 completed success (job metadata only).

Pending_User_Execution folder fully listed in one page: 22 entries, none identified as SQL Tamil; no deletions. No manual dispatch, main, merge, or release.

NEXT: recover exact canonical DISCOVERY09 specification and implement Stage18 only within its contract, retaining Stage17 evidence and all prior regressions.
