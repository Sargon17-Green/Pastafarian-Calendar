# Stage26 / DISCOVERY13 — SHORT_REJECTION

## Frozen plan and scope

The frozen plan at 0c2bad7393f4d66b77f884520f8ab6f5025feedd, docs/CALENDAR_55_STAGES.csv row 26, defines DISCOVERY13_SHORT_REJECTION with expected evidence EXPECTED_RED_AND_LIVE_LEGACY_PATH.

Baseline HEAD: 22d0f859c3692751c564507ac512885cf296176d.
Production source blob: 93b49e490ff3ba24dbd240ed16d980d3f51b5959.
Stage25 production AskBowl is accepted and remains unchanged. NormativeOracle is the live legacy implementation.

## Live legacy path and safe controls

For each of the twelve Stage20 scenarios and six bowl IDs:
- Construct production and legacy AskBowl streams with Seal=1 and verify the stream values match.
- Exercise NormativeOracle.ChooseRankShort for N=1, N=7, and N=M, where M=2^127-1.
- Check invalid N values 0, -1, and M+1 all raise ERangeError.

This yields 72 streams, 216 safe short-rank queries, and 216 invalid-domain rejection checks.

## Expected RED: linear rejection cost

Choose N=M div 2 + 1. Then Q=floor(M/N)=1 and Limit=N. The legacy ChooseRankShort implementation increments K by one until AnswerAt(Stream,K) is <= Limit.

The independent integer oracle computes the exact number of increments required for every stream without executing the loop:
- 37/72 streams require at least one rejection.
- The maximum required K is 170099574147693772611658117616551289067.
- The deterministic worst case is scenario 9, bowl 3, First=85112201043010074985872837957274869524, DirectionStep=+1.

The Native child process executes the actual legacy ChooseRankShort for that exact case under a 2-second watchdog. Expected result: exit 124 with the entry marker and no completion. The unbounded legacy loop is never allowed to run outside the watchdog.

A modulo-only control that skips rejection differs from the correct accepted result on 37/72 streams.

## Independent oracle

The Python oracle uses Python integers, the frozen Stage20 canonical pre-stir bowls, the accepted Stage23 post-stir model, and the independent circular successor formula. It computes AskBowl First/DirectionStep, AnswerAt, the first accepted K, rank, and the high-N rejection count. It does not execute Pascal code.

## Acceptance gates

- FPC 3.2.2 Native exit 0 for 72 streams, 216 safe ranks, and 216/216 invalid-domain rejections.
- Stage25 production AskBowl regression 72/72 and its independent oracle.
- The exact legacy high-N child exits 124 under the 2-second watchdog; marker matches scenario 9/bowl 3.
- Independent oracle confirms 37/72 high-N rejections and the exact maximum K above; modulo-only control RED 37/72.
- Exact changed-path and source/oracle locks; no production source change in this discovery stage.
- Strict UTF-8, manifest, ZIP CRC, and SHA256 audit.

Initial implementation status: IMPLEMENTED_NATIVE_PENDING. Stage26 is not accepted until the exact-SHA Native run, expected timeout, independent oracle, and artifact audit complete.


## Direction-aware correction and acceptance (2026-12-05)

The legacy loop advances by DirectionStep and wraps in the positive ring. For First>Limit, step +1 first reaches 1 after K=M-First+1 and returns rank 1; step -1 reaches Limit after K=First-Limit and returns rank N. Correct maximum K is 85028982417459156745814465758609236204 at scenario 9 / bowl 3 / step +1, expected rank 1. The earlier step+1 formula and rank-N expectation were incorrect for 17 of 37 rejected streams and are superseded.

**Corrected acceptance:** PASS on exact verification SHA 1008a6f059108d6bd5a1377b16fc6100e7302b7e; run 47520115181, job 145674320923, artifact 15932049649, artifact SHA256 ee0f92a8d8d6ccba1a0b0768588db64c6f68abb8a97f493b0bef3a7952e70a44. Safe 216/216, invalid 216/216, 37/72 high-N rejections, expected timeout exit 124, zero unexpected.
