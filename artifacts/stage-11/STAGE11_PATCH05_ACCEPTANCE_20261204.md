# Stage11 PATCH05 acceptance — 2026-12-04

PROJECT_ID: PC-BRANCH-SQL-TAMIL
Branch: SQL+தமிழ்
Tested commit: 41ebcf239be2392d33e6d13dc5c17c47a0493ac0
Run: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46932702902
Job: 143645747540 (isolated-patch05), completed success, all 11 listed steps successful.
Original artifact: 15633584955; 29526 bytes; SHA256 4c79cb701adc91b011e3a0a8b90f3379461ddde37fad34516afbfac30b553801.

## Independent evidence audit

Decoded job log confirms exact checkout, PostgreSQL 17.12, REFERENCE_EXIT=0, CANDIDATE_EXIT=0, PATCH05_ACCEPTANCE_GATES=PASS, and upload digest/ID matching live metadata. Original ZIP independently downloaded and hashed; CRC 12/12; internal manifest 11/11 verified. Versions match branch, project, tested SHA and Stage10 tested SHA. Prior source locks 43 distinct entries; source SHA256 manifest 92 entries (unbundled source bytes not independently rehashed). Source blobs inspected: implementation f3e1b25022649a0eb3f47189d07f80b6ebb4da9e; test dc31a4ac4ff1fb5066c48ccf463102c66915e05c; contract 12494af0b227bda94658f36bf41297bd91ace681.

All 17 PATCH05 assertion labels independently parsed from candidate.txt with value 1; 78 total scalar assertion labels with value 1. Frozen oracle CSV independently parsed: 184 distinct case/drop keys, all legacy != normative; 28 distinct case/k keys, reverse index k->8-k verified 28/28, legacy discrepancy 24/28. Candidate per-row values are not separately exported: runtime SQL assertions against the independent reference were verified, not independently re-compared from per-row candidate exports. Stage10 RED preserved, normative corrected hidden/prior 28/28 each, visible 184/184, production controls 28/28 and 184/184, prefix 46/46, bounds 184/184, repeatability, prior definitions, language/strictness, routing, invalid domains, and isolation 4/4. Exact Stage01 and Names Lock push runs 46932702981 and 46932702930 completed success (metadata only, not separately re-audited). No new CI dispatch.

## Decision

Stage11 PATCH05 ACCEPTED GREEN within existing measured contract. Four parallel SQL functions added by the tested implementation; store remains reversed, lookup uses 8-k, legacy retained. No change to numbered production SQL or prior overlay history. Do not run the obsolete CI trigger PS1. Next: Stage12 canonical DISCOVERY06; recover exact original contract before implementing isolated expected-RED overlay and independent oracle, preserve accepted Stage01-11. No main/merge/reset/release/publication.
