# Stage37 / PATCH18 — production stepwise target-year locator

## Contract

Add `TSelecaoAnosPatch16.LocateYear(C,TargetDay):TSelecaoAno`. It must start at `Year5000(C)`, repeatedly call exactly one `NextYear` while the target is after the current closing gate, or exactly one `PreviousYear` while the target is at/before the current opening gate, and return only when `open < TargetDay <= close`.

The production path must not use a 365-day guess, direct year-number jump, or skip. Each call must make strict gate-boundary progress. A finite 1,024-step guard protects the walk; this exceeds the maximum traversal implied by the current +/-4096 gate-index envelope and the minimum six-gate separation between consecutive year boundaries.

## Native contract

- Reuse all 12 Stage36 target vectors and add three calculation-day anchor cases (C-1, C, C+1; K=0): K in `{-240,-120,0,120,240}`, delta in `{-1,0,1}` (15 cases total).
- Independently construct the one-year path from Year5000 using NextYear/PreviousYear and count steps.
- Require production LocateYear to match that explicit path in year number, opening/closing indices and days, candidate count, candidate array length, rank, question day and selector seal.
- Compare the result to the independent test-only `TNormativeCalendar.LocateYear` wrapper (the existing independent `FindTargetYear` algorithm).
- Verify `open < target <= close`, exact gate identity, 64-step discovery bound and 365 telemetry arithmetic. The telemetry guess is computed only after the result and is not used by production.
- Static source audit requires Year5000, NextYear, PreviousYear and MAX_YEAR_STEPS in the method, and forbids a 365 reference inside the production method.
- Stage35, Stage36 and Stage33 regression workflows are expected to run on the same production SHA.

Stage37 remains NOT_ACCEPTED until Native, independent oracle, artifact/manifest verification and regression CI all pass. No main/merge/release.


## Final acceptance — 2026-12-07

Stage37 is `ACCEPTED_BOUNDED_PATCH18`. Exact Native run/artifact, 15/15 results, source hash, same-source Stage32/35/36 regressions, current-head Stage33 regression, and the explicit partial-only Stage33 status are recorded in `docs/STAGE37_ACCEPTANCE_20261207.md`.
