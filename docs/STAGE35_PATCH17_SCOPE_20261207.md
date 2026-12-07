# Stage35 / PATCH17 — equal-length Year5000 tie repair

## Contract

Source: canonical general `06-implementation-prompt.md`, version 1, lines 822–828. Legacy behavior is a stable sort by length only. PATCH17 must run **after** that sort: find each contiguous equal-length run and sort only that run by earlier opening gate. Do not replace the implementation with a global two-key sort.

## Bounded implementation

- Production target: `TSelecaoAnosPatch16.Selecionar` in `src/Stage33YearSelection.pas`.
- Preserve the existing stable insertion sort by exact BigInt length unchanged.
- In a second pass, identify maximal runs with equal exact BigInt lengths and insertion-sort only each run by exact BigInt `Abertura` ascending.
- Preserve stable order where opening gates compare equal.
- Do not alter candidate enumeration, six-interval separation, 252..5778 length filter, Year5000 gate bounds, sauce/rank, or the existing three selector APIs.

## Independent acceptance oracle

- Four synthetic strictly increasing gate schedules; calculation day F-1, F, F+1.
- Independently enumerate all candidate pairs by Cartesian product, require opening < calculation day <= closing, index separation >=6, and exact length 252..5778.
- Canonical order is exact length ascending, then opening gate day ascending.
- Compare the complete ordered list, candidate set, count, rank and selected pair.
- Run both the normal production enumeration and a QA-only temporary overlay that reverses the candidate array immediately before `Selecionar`. The patched production tie-run pass must restore canonical order in the seeded run too.
- The Stage33 integration probe independently checks Year5000, NextYear and PreviousYear, Sauce/rank, boundary lengths 251/252/5778/5779/5781, shared boundaries, inconsistent anchors and empty refusal.
- Retain Stage30–32 exact regressions and Names Lock.

The overlay is never committed or imported into production. A seeded success proves repair sensitivity, not historical RED. Stage35 remains NOT_ACCEPTED until exact-SHA Native jobs, complete artifact verification and independent differential all pass.


## First Native attempt — 2026-12-07

Run 47877356311/job146832539419 on SHA cf3d431326cc9009063d435faa5a90be3ba4be3a: production baseline and QA-seeded Native steps both completed successfully. Each produced 12/12 cases, 746 candidates, 99 equal-length runs and zero differences; the baseline and seeded actual.tsv files were byte-identical. Both runtime stderr files were empty. Artifact 16084164701 SHA256 4c89466c7bc29086c7f0354d0a12a51049335ec0b24861d761a9ef88587e9714; ZIP CRC PASS; native manifest 7/7 and seeded manifest 8/8. The seed diff only adds a local variable and reverses the Year5000 enumeration in a temporary overlay.

The same run's all-selector integration step and Stage33's parallel integration step exited 217 at line 94 of the independent test oracle. The failure was the test's compound Pascal `and` guard indexing `Pairs[N]` under complete boolean evaluation, not a production selector failure. Replaced it with a nested range guard. The Stage35 workflow now also requires the oracle's exact `NO_DUT_DIVERGENCE` line, so a nonzero differential cannot pass silently. Stage35 remains NOT_ACCEPTED pending the corrected rerun and the remaining regression jobs.


## Second Native attempt — 2026-12-07

Run 47878007969/job146834821813 stopped at the Stage35 baseline source-lock preflight because the workflow still pinned the previous Stage33 probe blob. No Native compile or run occurred in that attempt. Stage33 run 47878007971/job146834821793 compiled but the integration probe exited 217: the new independent tie-run oracle used N before assigning the candidate count. Moved the count assignment before sorting and updated the workflow's exact probe SHA lock. The artifact upload now warns rather than creating a secondary failure when a preflight exits before evidence files exist. Production source SHA 92992e615ff24b6380d7a5245192b2162e7dd6e1 is unchanged. These are harness defects only; Stage35 remains NOT_ACCEPTED until the corrected exact-SHA rerun and regressions pass.


Stage35 final acceptance is recorded in `docs/STAGE35_ACCEPTANCE_20261207.md`; see that record for exact-SHA Native, artifact, differential and regression evidence.
