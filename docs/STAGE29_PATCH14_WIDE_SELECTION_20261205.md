# Stage29 / PATCH14 — WIDE_SELECTION

## Frozen plan and baseline

The frozen 55-stage plan at commit 0c2bad7393f4d66b77f884520f8ab6f5025feedd, docs/CALENDAR_55_STAGES.csv row 29, defines PATCH14_WIDE_SELECTION with expected evidence LEGACY_RETAINED_AND_FULL_REGRESSION_GREEN.

Baseline branch HEAD: 055e075884ee7edfdd34f2cca4d5f16c1ef86184.
Baseline production source blob: 6ebbd06839f4359b833575ad1b26ba53145b92ef.
Stage28 accepted discovery SHA: 715b6eb99973bdcb6fa393ffb1c0c279ceca88d3.
BigInt and NormativeOracle remain frozen and unchanged.

## Production contract

Add public function ChooseRankWide(Stream,N), with the same stream validation as ChooseRankShort and domain N>M. It must implement the legacy wide-selection result without a loop over rejected ranks.

Let M=2^127-1. Choose the smallest integer Places>=1 for which Space=M^Places>=N. Define:
- AnswerAt(j)=1+((First-1+j*DirectionStep) mod M)
- Wide=1+sum((AnswerAt(j)-1)*M^j), j=0..Places-1
- Limit=floor(Space/N)*N

The exact legacy algorithm walks Wide by DirectionStep modulo Space until Wide<=Limit. If Wide>Limit and DirectionStep=+1, it wraps and first reaches 1 after K=Space-Wide+1, so rank is 1. If DirectionStep=-1, it first reaches Limit after K=Wide-Limit, so rank is N. Otherwise rank is ((Wide-1) mod N)+1. Production computes Wide and Limit in O(Places) BigInt operations and returns the direction-correct rank immediately; it must not iterate K times.

## Native corpus and independent oracle

Use the frozen twelve Stage20 scenarios and all 72 AskBowl streams. Test:
1. N=M+1 (2 places), live-legacy differential.
2. N=M^2 (2 places), live-legacy differential.
3. N=M^2+1 (3 places), live-legacy differential.
4. N=M^3 (3 places), live-legacy differential.
5. N=floor(M^2/2)+1 (2 places), production-only; never call the legacy loop for this N.

The first four controls have zero legacy rejections across all 72 streams and must match live NormativeOracle.ChooseRankWide 288/288. For the high-N production-only case, the independent oracle must match all 72 results; 37/72 require legacy rejection, with maximum K 28940942851610455419556242392158413431049767479421910429339904078743150264322 at scenario 9 / bowl 3 / DirectionStep +1.

Also test N=0,-1,M against production and legacy (216/216 ERangeError), four invalid stream controls (First=0, First=M+1, DirectionStep=0, DirectionStep=2), and four valid edge streams (First=1 or M, DirectionStep=+1 or -1).

## Required regressions

- Stage28 discovery regression on the patched source: 144/144 safe legacy rows, 216/216 invalid rows, and the bounded 2-second legacy high-N timeout exit 124 with the entry marker and no completion marker.
- The Stage27 workflow is triggered by the production-source change and must remain green, including its accepted Stage25/26 regression path.
- Stage01, canonical Names Lock, and all other source-triggered prior-stage workflows must complete successfully on the exact patch SHA.
- Stage29 Native and independent Python-integer oracle must match all 360 wide queries, 216 invalid-N checks, four invalid-stream controls, and four edge controls.
- Artifact SHA256, manifest, ZIP CRC, strict UTF-8, exact changed-path and source/oracle locks must pass.

No change to BigInt, NormativeOracle, accepted prior oracles/probes, plan, main, merge, release, or publication.
Initial status: IMPLEMENTED_NATIVE_PENDING. Stage29 is not accepted until exact-SHA Native, Stage28/Stage27 regressions, all triggered prior-stage CI, independent oracle, and artifact audit complete.


## Cross-stage direction correction (2026-12-05)

The same legacy walk governs short and wide selection. ChooseRankShort is corrected alongside ChooseRankWide: for a rejected starting value, +1 wraps to rank 1 and -1 reaches rank N. Stage26/27/28 prior high-N oracle acceptances were reopened because their +1 formula was incorrect; corrected Stage26/27/28 workflows must pass on the same final SHA.


## Final direction-aware Native acceptance (2026-12-05)

**Decision:** Stage29/PATCH14_WIDE_SELECTION ACCEPTED on exact verification SHA 1008a6f059108d6bd5a1377b16fc6100e7302b7e. Run 47520115151, job 145674320555, artifact 15932623590, SHA256 badc4c895db73bb9259a98dc98a709bc592db28f60c578ad0f4bbafcd467feff. Production 360/360; legacy safe 288/288; high expected 72/72; invalid 216/216; invalid-stream 4/4; edge 4/4; Stage28 regression PASS. The corrected Stage28 high table has 37/72 rejections (17 step +1, 20 step -1), correct max K 14466931696945930991609869266072424949561160579677309156139393381469893165058, expected rank 1 for the maximum step+1 case. Outer artifact CRC PASS; manifest entries verified.
