# Stage11 PATCH05 — correct lookup over reversed hidden storage

PROJECT_ID: PC-BRANCH-SQL-TAMIL
Branch: SQL+தமிழ்
Base: a44f27dfd24d92ae9b81af17e4252f741dc4bd27
Stage10 tested SHA: a0cab028e31f515c60656e6e5e309ff79759e703
Stage10 report commit: 4335dc0581fb8ade10f3a93c0a825053d216337a

## Canonical correction

The canonical 06-implementation-prompt.md contains the Stage11 PATCH05 rule under **“טלאי 05 — נסתרות מאוחסנות הפוך”**: storage remains [hidden7, hidden6, ..., hidden1]; every lookup of hidden slot k uses stored[8-k]. The array must not be reversed.

A source-reference discrepancy was found and recorded: the Stage10 README points to lines 685–691, but those lines in the located canonical prompt describe PATCH04. The PATCH05 section appears later in the same source file and states the rule above. This implementation follows the actual PATCH05 section, not the stale line pointer.

## Measured contract

- Input: the unchanged Stage10 hidden store, cardinality exactly 7, ordered [h7,...,h1]; k in 1..7.
- Hidden lookup: hidden_value_patch05(store,k) = store[8-k].
- Prior slot: positive slots delegate to the unchanged Stage10 legacy prior resolver; slots 0..-6 map k=1-slot through the corrected hidden lookup; other slots return NULL.
- Visible build: one MATERIALIZED hidden-store creation per 46-drop build; preserve the store order and carry the same store through the recursive build. No persistent/global cache.
- Arithmetic: preserve the Stage10 11-grind visible arithmetic, SAVE operations, stone snapshot and prefix-length guard.

## Independent oracle and gates

The workflow reuses the frozen Stage10 independent oracle in the separate baseline_ref database. Its four frozen day-pairs yield 28 hidden slots and 184 visible drops. The candidate database contains only the production namespace and Stage01–10 overlays.

Required outcomes:
- Corrected hidden lookup and negative/zero prior access: 28/28 equal the independent normative values.
- Corrected Stage11 visible route: 184/184 equal the independent normative oracle.
- Positive visible prefix: 46/46 unchanged.
- Stage10 legacy remains testable and unchanged: 24/28 hidden slots remain RED; all 184 legacy visible rows remain RED and match the frozen legacy oracle 184/184.
- Existing production visible route remains the normative control: 184/184.
- All prior Stage01–10 regressions, production isolation 4/4, repeated invocation, invalid-domain behavior, output bounds, function language/immutability/strictness, route/scope and prior-definition preservation pass.

The SQL adds exactly four parallel functions: hidden_value_patch05, prior_value_patch05, one_visible_drop_patch05, and visible_drops_patch05. It does not rewrite Stage10 legacy functions or modify sql/05_stage02_hidden_drop.sql / sql/06_stage02_visible_drops.sql.

## Execution bounds

PostgreSQL/psql 17.12; one isolated Docker container with --network none, 2 CPUs and 2 GiB RAM; 600-second statement timeout; 900-second bounded step timeout; archived logs, exit codes, source locks, and SHA256 manifest. CI completion is not inferred from queue state.

No main, merge, reset, release, or publication.
