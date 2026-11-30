# Stage08 DISCOVERY04 — acceptance evidence (2026-11-30)

PROJECT_ID: PC-BRANCH-SQL-TAMIL
Accepted scope: canonical Stage08 DISCOVERY04 expected-RED lane only; not whole-program integration or release.

Exact source checkout: `54904075741fc7f3657559878dfc9f29bb359503`; branch `SQL+தமிழ்`; parent is accepted Stage07 SHA `81bc133de2418b8aa4c741ca74d4b7229649ef7a`. Run 46505575741 completed/success; job 142154796513 completed/success; Stage01 Native run 46505575806 and Names Lock run 46505575496 also completed/success on the same checkout.

Artifact 15420736554: 18,628 bytes; raw SHA-256 `a6d82f45aac0cfdebc8a697a12f62fd57353efc28a1507a313aebd94d55910e1`; ZIP CRC 16/16; internal artifact manifest 15/15. Eight baseline locks plus 27 stage locks (D01/P01/D02/P02/D03/P03/D04) = 35 exact Git blob locks; `source-sha256.txt` contains 35 entries.

PostgreSQL/psql 17.12; candidate and independent reference databases were separate; candidate and reference exits both 0. The reference oracle verified 230/230 normative numeric fields. Candidate verified 46 rows and 230 fields; actual sequential legacy output matched the independently frozen legacy fixture 230/230. Expected RED was exactly 45/46 divergent rows and 224/230 divergent fields; seed control, first-transition control, all prior definitions unchanged, route/scope, repeated invocation and production isolation 4/4 all passed.

Raw artifact parsing independently confirmed 46 rows, 45 row mismatches and 224 scalar field mismatches. The RED is the intended discovery result, not a CI failure. Stage08 is accepted within this exact contract.

After the tested SHA, two QA-only commits added one isolated Stage02 reconstruction workflow. Git compare `54904075741fc7f3657559878dfc9f29bb359503...bc2e0fe1b442caf2016c94bf661842ab12b94e7d` is ahead 2/behind 0 and lists only that added workflow; no Stage08 or production SQL source changed. The current-HEAD automatic Stage01 Native regression run 46516097910 completed/success at `bc2e0fe1b442caf2016c94bf661842ab12b94e7d`, artifact 15425057345, raw SHA-256 `e302a54c4fc0829e7898d815d2766bdd75fc361bccf25b10cac7a9c3008b449c`, CRC 3/3, with 52 + 7 + 3 + 4 = 66 assertions. Current-HEAD Names Lock run 46516097914 completed/success.

Next canonical stage: Stage09 PATCH04 — preserve the actual legacy call on a clone, take one old-state snapshot, overwrite all five results from that snapshot, and route the 46-state builder through the patch. No main, merge, reset or release.
