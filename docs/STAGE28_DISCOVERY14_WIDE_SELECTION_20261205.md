# Stage28 / DISCOVERY14 — WIDE_SELECTION

## Frozen plan and baseline

The frozen 55-stage plan at commit 0c2bad7393f4d66b77f884520f8ab6f5025feedd, docs/CALENDAR_55_STAGES.csv row 28, defines DISCOVERY14_WIDE_SELECTION with expected evidence EXPECTED_RED_AND_LIVE_LEGACY_PATH.

Baseline branch HEAD: b4fbf66bca593d47d129e6392385396a968d99ab.
Production source blob: 6ebbd06839f4359b833575ad1b26ba53145b92ef.
BigInt source blob: 6f7333e514a0dc2d6af0f0cbaaade230f372f189.
Live legacy oracle blob: cccddafdf05bc2eb409b060e6f873331b9e24d49.
Stage20 input generator blob: 3d9149a0cc1af3cc0dcbaebcc63e7fa4866b9df9.
Stage23 independent post-stir/order oracle blob: d8cf22bfee8b2ca9b4a6a426db4b95c2e805ae69.

## Live legacy path

The discovery target is the existing test-only live legacy implementation NormativeOracle.ChooseRankWide, reached through NormativeOracle.AskBowl. The production AskBowl stream and live legacy stream must agree for all 72 streams from the twelve frozen Stage20 date-pair scenarios.

For N > M, the legacy implementation chooses the smallest integer Places such that Space=M^Places >= N. It builds a base-M integer Wide from AnswerAt(Stream,J)-1 for J=0..Places-1, then repeatedly advances or retreats Wide by one modulo Space until Wide <= Limit, where Limit=floor(Space/N)*N. This loop is the discovery target; the stage does not add a production wide-selection API.

## Frozen bounded corpus and controls

M=2^127-1. All selected N values require exactly two base-M places.

- Safe control N=M+1. Across the frozen 72 streams, the independent oracle predicts no rejection.
- Safe upper control N=M^2. Limit=Space, so no rejection is possible.
- High-N discovery value N=floor(M^2/2)+1, with Space=M^2 and Limit=N.
- Invalid wide-domain controls N=0, -1, and M; the live legacy API must raise ERangeError.

Independent preflight over the frozen corpus predicts 37/72 high-N streams require at least one legacy rejection. The deterministic maximum is scenario 9 / bowl 3, DirectionStep=+1, First=85112201043010074985872837957274869524. Its exact legacy iteration count is 28940942851610455419556242392158413431049767479421910429339904078743150264322. The selected high-N call must be run only in a child process with a 2-second watchdog; expected exit is 124 and the entry marker must be captured. The unbounded loop must never run outside the watchdog.

## Independent oracle

The Python-integer oracle independently reconstructs the twelve-round bowl state from the frozen Stage20 canonical inputs using the accepted Stage23 integer model, derives the drop-46 circular successor and AskBowl First/DirectionStep, constructs the two-digit base-M Wide value, and computes the exact first accepted rank and rejection count without executing Pascal or the legacy loop.

It checks all 144 safe Native results, all 216 invalid-domain checks, all 72 high-N predictions, the 37/72 rejection count, and the exact maximum scenario / bowl / direction / K.

## Acceptance gates

- FPC 3.2.2 Native exit 0 for the 12 scenarios, 72 stream comparisons, 144 safe wide-selection queries, and 216/216 invalid-domain rejections.
- Both safe N controls complete in bounded time and match the independent Python-integer oracle exactly.
- High-N independent oracle: 37/72 require rejection; exact maximum K and scenario 9 / bowl 3 are reproduced.
- The selected live legacy high-N call emits its entry marker and is terminated by the 2-second watchdog with exit 124; no completion marker.
- Strict UTF-8, manifest, ZIP CRC, SHA256, exact changed-path and source/oracle locks.
- No production source, BigInt, NormativeOracle, Stage20 corpus, accepted Stage23/25/27 oracle or probe changes; no main, merge, release, or publication.

Initial status at implementation commit 715b6eb99973bdcb6fa393ffb1c0c279ceca88d3: IMPLEMENTED_NATIVE_PENDING. Stage28 was accepted on that exact SHA after the Native safe controls, bounded expected timeout, independent Python oracle, and artifact-integrity gates passed. See docs/STAGE28_ACCEPTANCE_20261205.md.
