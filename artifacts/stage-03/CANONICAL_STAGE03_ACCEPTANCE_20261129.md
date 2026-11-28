# Canonical Stage03 PATCH01 — acceptance
PROJECT_ID=PC-BRANCH-SQL-TAMIL
Date: 2026-11-29 (Israel)
Tested SHA: 921a181cff047b37f77e9b538e43638c1dd4708d
Branch: SQL+தமிழ்
Run: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46195028350
Job: 141134172358, completed/success. Decoded log confirms exact checkout, PostgreSQL/psql 17.12, 14 Git locks (8 baseline + 3 discovery + 3 patch), both exits 0.
Original artifact: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46195028350/artifacts/15282943819
4711 bytes; SHA256 efa849ff8179c8451f2f9bcbf5868f21bf194e44251b095d8758e4bd1232fa89 independently computed from downloaded ZIP and matched upload log and metadata. CRC 10/10, internal SHA256 manifest 9/9 independently recomputed. Source manifest lists 14 paths; source bytes not bundled, so not independently rehashed from ZIP.
Reference regression 52+7+3=62; independent normative oracle 4+12; production PATCH01 12/12; DISCOVERY01 4/4 GREEN with original legacy 3 RED + 1 control preserved; invalid 5/5; route/scope and bootstrap compatibility; isolation 4/4. All verified in archived outputs, not merely job conclusion. Independent Python arbitrary-precision integer comparison for all 12 named rows: old=x%M, actual=expected=1+(x-1)%M, M=2^127-1. Includes zero, negative multiples, M*M, and neighboring values.
Exact patch blob fa5eecee2f01510e6f17bd8ef50fa99f2e979e39: materializes old_remainder once, maps zero to M, preserves legacy helper; test blob 71427b627934d6053d4fe4fb4f4575e2e6b11420 confirms exact route and isolation.
Decision: canonical Stage03 PATCH01 ACCEPTED in isolated lane, following owner-authorized Stage02 reconstruction (not historical RED). Existing sql/00–27, slices and history retained. No new release, whole-calendar acceptance, merge, reset or manual dispatch. Metadata-only promotion follows. Next canonical Stage04 DISCOVERY02, only after retrieving its original contract and preserving separate discovery/patch order.
