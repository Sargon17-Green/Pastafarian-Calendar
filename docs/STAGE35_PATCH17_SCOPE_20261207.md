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
