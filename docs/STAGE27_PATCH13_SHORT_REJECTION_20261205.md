# Stage27 / PATCH13 — SHORT_REJECTION

## Frozen plan and baseline

The frozen 55-stage plan at 0c2bad7393f4d66b77f884520f8ab6f5025feedd, docs/CALENDAR_55_STAGES.csv row 27, defines PATCH13_SHORT_REJECTION with expected evidence LEGACY_RETAINED_AND_FULL_REGRESSION_GREEN.

Baseline HEAD: 2700011accbbdbd40b20f756944a2665464a33a2.
Production source blob before this patch: 93b49e490ff3ba24dbd240ed16d980d3f51b5959.
NormativeOracle remains unchanged and is the live legacy oracle.

## Production API and exact shortcut

Add ChooseRankShort(TPastafariAnswerStream, N) to production. Validate:
- 1 <= N <= M, where M=2^127-1
- 1 <= Stream.First <= M
- DirectionStep is exactly -1 or +1

Let Q=floor(M/N) and Limit=Q*N. The legacy path increments K and evaluates AnswerAt(Stream,K) until the answer is <= Limit.

Because DirectionStep is ±1 and AnswerAt traverses the ring modulo M:
- If First <= Limit, no rejection occurs. Return ((First-1) mod N)+1.
- If First > Limit, the first accepted answer is exactly Limit, regardless of direction. Since Limit is a multiple of N, the resulting rank is N.

Therefore production returns the exact legacy result in O(1) BigInt operations without iterating through K. This avoids the Stage26 worst-case K=170099574147693772611658117616551289067.

## Acceptance corpus

Use the twelve frozen Stage20 scenarios and six bowl IDs (72 streams):
- N=1, 7, M: 216 production-vs-legacy comparisons.
- N=M div 2 + 1: 72 production queries; compare to the independent Python-integer oracle, not the unbounded legacy loop.
- N=0, -1, M+1: 216 production and 216 legacy ERangeError checks.
- Invalid stream controls: DirectionStep=0 and First=0 both reject.

The Stage27 runner also re-executes the accepted Stage25 production AskBowl regression and Stage26 bounded discovery/expected-timeout regression. Existing source-dependent Stage19/20/21 and earlier CI workflows run on the production source change.

## Independent oracle

The Python oracle reconstructs the final bowls and circular successor independently, computes First/DirectionStep, then derives the short-rank result from the closed-form proof above. It separately calculates the legacy K for the high-N case and confirms 37/72 streams need nonzero K, with the exact Stage26 worst case.

## Scope exclusions

No changes to NormativeOracle, BigInt, Stage20 corpus, Stage25/26 accepted oracles/probes, wide-selection stages, main, merge, release, or publication.

Initial implementation status: IMPLEMENTED_NATIVE_PENDING. Acceptance was subsequently established on exact implementation SHA 599f0f5a6f80be866b9164ab64fb1331ec537a47 after the exact-SHA Native, Stage25/26 regressions, independent Python oracle, full prior-stage CI, and artifact-integrity gates passed. See docs/STAGE27_ACCEPTANCE_20261205.md.
