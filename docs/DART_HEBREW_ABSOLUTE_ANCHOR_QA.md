# Absolute anchor and previous-year QA
PROJECT_ID: PC-BRANCH-DART-HEBREW
Scope: QA only, KEEP_A_DEFAULT. Not a release or a new stage.

Input: fixed c=2026-11-28, serial day independently obtained from UTC civil dates.
Oracle: same-branch NormativeReference §O sauce/gap, starting at Foundation ordinal 0, never seeded by production. Retain positive prefix until strict right sentinel; enumerate eligible (open,close] pairs (at least 6 gaps, 252..5778 days) containing c, sorted length then opening gate. Independently derive bowl 1 seal 10 rank. Enumerate previous pairs sharing the selected opening gate in increasing length; choose bowl 1 seal 12 with fixed c and boundary day. Derive both expected records before any production call.

Compare counts, ranks, ordinals, serial days, length, eligibility, year labels, question gate/seal and ownership of the shared boundary and next day. No production weave, no cross-branch fixture. This is modern positive-domain coverage, not all-date or full five-field §V coverage.

Bounds: at most 400000 positive gap evaluations, 700000 ms prefix and 1000000 ms total; CI process timeout 1000s, job 20m. SDK 3.13.2. Required evidence: source SHA, SDK, format zero changes, analyze success, ABSOLUTE_ORACLE record and PRODUCTION_ABSOLUTE_ANCHOR_PASS, job success and artifact digest. Until completed evidence this gate is NOT_ACCEPTED. Next: independent §V count/rank/lex/seal32 for interior days.
