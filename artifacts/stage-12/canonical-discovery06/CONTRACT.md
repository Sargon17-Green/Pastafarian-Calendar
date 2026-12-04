# Stage12 DISCOVERY06 — contract recovery and overlap audit

PROJECT_ID: PC-BRANCH-SQL-TAMIL
Branch: SQL+தமிழ்
Accepted Stage11 tested SHA: 41ebcf239be2392d33e6d13dc5c17c47a0493ac0
Acceptance report: artifacts/stage-11/STAGE11_PATCH05_ACCEPTANCE_20261204.md
Canonical source: original 06-implementation-prompt.md, 2026-08-26, lines 703–707, 967–968, 3604–3619.

Canonical legacyPrior(dropStore,i,back) reads dropStore[i-back] only. It cannot resolve nonpositive history slots. PATCH06, not DISCOVERY06, is the canonical adapter for slot<=0 (hidden k=1-slot). In PostgreSQL, ordinary one-based array indexing out of range returns NULL.

Important overlap: the accepted Stage11 prior_value_patch05 already explicitly maps slots 0..-6 to hidden k=1-slot. Preserve that exact accepted implementation and report; do not claim that Stage11 lacks this adapter or mutate accepted evidence. Stage12 must expose a distinct isolated historical legacy history route while retaining the corrected Stage11 route as a control, with no retrospective claim and no premature Stage13 acceptance.

## Proposed measurable gate, not observed results
- Isolated SQL legacy resolver reads visible array at i-back only, with a separate visible-drop route calling that resolver for the real back offsets 1, 3, 7. Retain reverse hidden storage and correct Stage11 hidden lookup; no replacement of prior overlays or numbered production SQL.
- Independent index oracle: enumerate i=1..46 and back in {1,3,7}. Exactly 138 lookups; 11 nonpositive slots (1+3+7), 127 positive slots. On a non-null one-based visible prefix with distinct values, legacy must yield NULL on the 11 nonpositive lookups and equal the expected visible value for all 127 positive lookups. Corrected reference maps nonpositive slots to hidden1..7 by k=1-slot; distinct hidden fixture values ensure non-null. Validate boundary and out-of-domain behavior separately.
- Run the actual legacy visible path on four frozen independent Stage10/11 day-pairs; capture missing history and resulting SQL values, compare with normative 184-row oracle and Stage11 control. Derive exact downstream expectation from strictness and actual arithmetic before asserting; do not invent a numeric mismatch or treat NULL as a valid date value.
- Preserve Stage01–11 gates, 28 hidden control values, 184 corrected visible values, previous function definitions, isolation and source locks. Independent baseline and production-only candidate DB; PG17.12, 2 CPUs/2GiB, bounded watchdog, archive raw SQL results and hashes.
- Stage12 remains NOT ACCEPTED; no Native execution here. Stage13 only after genuine expected RED and all acceptance gates. No main, merge, reset or release.
