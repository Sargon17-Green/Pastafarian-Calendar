# Stage14 / DISCOVERY07 — GRIND_ZERO_ONE

**Owner authorization:** explicit approval received 2026-12-02 in the active project conversation. The authorization is limited to this Stage14-only artificial discovery fault.

**Historical status:** a bounded audit of sampled production milestones did not identify a genuine visible-grind implementation or a genuine historical zero/one defect. This experiment therefore makes no historical-defect claim. It does not retroactively alter Stage13 or the accepted history.

## Exact seeded mutation

The canonical visible-grind table has eleven rows stored with zero-based indices 0..10. Logical steps are r=1..11; the normative selector is row = r-1.

The single intentional mutant is isolated in test/Stage14SeededLegacy.pas:

- r=1: select row index 1 instead of 0.
- r=2..11: select r-1 unchanged.
- Reject r=0 and r=12 before table access.

The mutation affects only the selected coefficient/stone row. It does not change the arithmetic, constants, SAVE operation, previous-drop inputs, hidden-drop history, Stage13 source, or test/NormativeOracle.pas. The seeded step is evaluated on the same normative pre-step input as its control; its output is not fed into the next step. This isolates the intended RED to one logical step and prevents propagation from contaminating the ten MATCH controls.

## Independent measurable contract

- Language under test: Object Pascal / Free Pascal 3.2.2.
- Independent oracle: docs/stage14_grind_zero_one_oracle.py, Python arbitrary-precision integers, derived from the pinned normative README section G. It generates each step input and both expected outputs independently.
- Corpus: 12 offsets on each side of the foundation day, all 144 ordered calculation/target pairs; 46 visible drops per pair; 11 isolated logical grind steps per drop.
- Total isolated comparisons: 144 × 46 × 11 = 72,864.
- Expected classification on identical inputs: 6,624 seeded RED at r=1; 66,240 MATCH at r=2..11; zero unexpected.
- Full-chain control: all 6,624 complete visible-drop chains must match the unchanged NormativeOracle.BuildVisibleDrops and the independently generated Python chain corpus.
- Canonical anchors: seven hidden-drop anchors plus visible drops 1 and 46; all nine exact values are independently regenerated and checked in Native.
- Negative checks: both normative and seeded step functions reject r=0 and r=12 (4/4).
- Resource bounds: 1 GiB virtual memory, 90-second compile, 300-second Native probe, bounded oracle execution, GitHub Actions job timeout 20 minutes.

## Native evidence and acceptance gate

Require exact source SHA and tree SHA; FPC 3.2.2; successful compilation; Native exit 0 with empty stderr; byte-exact regeneration of expected step/full-chain corpora; 72,864 exact Native step rows; exact 6,624 RED / 66,240 MATCH classification; 6,624 full-chain matches; nine canonical anchors; four negative checks; SHA-256 manifest; and completed prior-stage regression evidence on the same code SHA (Stage01/02/03 push workflows, Stage05/07/09/11/12/13 bounded regression runners, and Canonical Names Lock).

The expected RED is a successful discovery outcome, not a Native process failure. Passing this harness alone does not accept Stage14. Stage14 acceptance remains subject to independent review of run, job, checkout SHA, logs, artifact, hashes and all regression gates. Stage15 remains unstarted until that review accepts Stage14. No main/merge/release is authorized.
