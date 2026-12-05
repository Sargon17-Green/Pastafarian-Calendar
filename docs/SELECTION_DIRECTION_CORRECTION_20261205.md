# Selection rejection direction correction — 2026-12-05

The live test-only legacy implementation in `test/NormativeOracle.pas` advances the wide value by `DirectionStep` and wraps it into the positive ring. The previous independent formulas incorrectly assumed that both directions first reach `Limit`.

For ring size `Space`, `Limit=floor(Space/N)*N`, and starting value `W>Limit`:
- `DirectionStep=+1`: increment to `Space`, wrap to 1; first accepted value is 1. Thus `K=Space-W+1`, rank 1.
- `DirectionStep=-1`: decrement to `Limit`. Thus `K=W-Limit`, rank N.
- If `W<=Limit`, no rejection occurs and rank is `((W-1) mod N)+1`.

This applies to both short and wide selection.

## Corrected frozen-corpus metrics

Stage26/Stage27 short high-N, `N=floor(M/2)+1`:
- 37/72 rejected streams: 17 step +1, 20 step -1.
- Correct maximum K: `85028982417459156745814465758609236204`.
- Maximum case: scenario 9 / bowl 3 / step +1; expected rank 1.
- Safe 216/216 and invalid 216/216 controls remain unaffected.

Stage28/Stage29 wide high-N, `N=floor(M^2/2)+1`:
- 37/72 rejected streams: 17 step +1, 20 step -1.
- Correct maximum K: `14466931696945930991609869266072424949561160579677309156139393381469893165058`.
- Maximum case: scenario 9 / bowl 3 / step +1; expected rank 1.
- Stage28 safe 144/144 and invalid 216/216 controls remain unaffected. The bounded 2-second legacy timeout exit 124 remains valid; only former high-N expected K/rank values are superseded.

Production `ChooseRankShort` and `ChooseRankWide` now branch on DirectionStep. Stage26, Stage27, Stage28 and Stage29 oracles are direction-aware. Earlier Stage26/27/28 high-N acceptance is withdrawn until corrected exact-SHA workflows and artifact audits pass. `NormativeOracle` and `BigInt` remain unchanged.
