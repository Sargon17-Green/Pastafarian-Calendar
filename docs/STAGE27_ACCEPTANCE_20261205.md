# Stage27 / PATCH13_SHORT_REJECTION — acceptance record

Date: 2026-12-05

## Frozen scope and exact source

- Plan: `docs/CALENDAR_55_STAGES.csv`, frozen at `0c2bad7393f4d66b77f884520f8ab6f5025feedd`, row 27.
- Branch: `Object-Pascal+Português`.
- Exact implementation and verification SHA: `599f0f5a6f80be866b9164ab64fb1331ec537a47`.
- Parent: `2700011accbbdbd40b20f756944a2665464a33a2`.
- Tree: `d3b3310bce773d4be643e062100df0c003ffa21f`.
- Baseline production blob: `93b49e490ff3ba24dbd240ed16d980d3f51b5959`.
- Normative legacy oracle lock: `cccddafdf05bc2eb409b060e6f873331b9e24d49`.

## Exact-SHA Native

GitHub Actions run [47512603084](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47512603084), job `145651054624`, completed SUCCESS on the exact implementation SHA above, branch `Object-Pascal+Português`, FPC 3.2.2.

Native exit 0. Results: 12 scenarios, 72 streams, 216/216 safe production-vs-legacy rank comparisons, 72/72 high-N production results, 216/216 invalid-N rejections in production and 216/216 in the live legacy oracle, 2/2 invalid-stream controls, zero unexpected mismatches.

## Independent Python-integer oracle

A separate integer-only recalculation from the frozen Stage20 corpus independently reconstructed the 72 AskBowl streams and compared all 288 expected/native rows. Result: 288/288 exact, zero mismatches. For (N=M\operatorname{div}2+1), 37/72 streams require rejection. The maximum legacy iteration count is `170099574147693772611658117616551289067`, scenario 9 / bowl 3 / direction +1. The high-N legacy loop was not run unbounded; its Stage26 bounded discovery regression retains the expected exit 124.

## Accepted Stage25/26 regressions

The Stage27 runner re-executed both accepted regression paths on this exact source:
- Stage25: 72/72 production AskBowl, 72/72 next-bowl, 72/72 final-bowl values, 12/12 retained drop-46 latches, 2/2 invalid controls; linear-clamp diagnostic 12 RED / 60 MATCH; zero unexpected.
- Stage26: 72 streams, 216/216 safe ranks, 216/216 invalid-domain checks, 37/72 high-N rejections, exact maximum (K) above, and bounded legacy timeout exit 124 as expected; zero unexpected.

## Full prior regression CI

The following runs and jobs completed SUCCESS on the exact implementation SHA: Stage01 `47512602977/145651054353`; Stage02 `47512603033/145651054509`; Stage03 `47512602979/145651054391`; Stage05 `47512603021/145651054606`; Stage07 `47512603013/145651054472`; Stage09 `47512602986/145651054363`; Stage11 `47512602960/145651054194`; Stage13 `47512602982/145651054403`; Stage19 `47512603019/145651054495`; Stage20 `47512602995/145651054365`; Stage21 `47512602949/145651054227`; Canonical Names Lock `47512603056/145651054617`. Stage19's additional prior-regression job `145651054776` also completed SUCCESS; Stage05/07/09/11/13/15 current-SHA and Stage12 historical accepted-SHA sub-regressions all exited 0. Stage25/26 were re-executed by the Stage27 job itself.

## Artifact and scope audit

Artifact `15929428008`, 1,111,631 bytes. GitHub metadata digest, uploader log digest, and independently computed outer ZIP SHA-256 all match: `1e0bb4956e7d23da721e1c07e94cb18d6b60aec9ac3a85498a775d2401213689`. Outer ZIP CRC passed; manifest verified 54/54 entries; nested bundle contains 52 members and passes CRC; strict UTF-8 passed. Manifest digest: `da04d2603bc3dadeaea7618fb61d2056047c3cec9b7a652196074cd3c4baf2e6`.

The runner's exact changed-path/source-lock guard passed. Relative to the frozen Stage27 parent, production source changed by 23 additions and zero deletions. `src/BigInt.pas`, `test/NormativeOracle.pas`, and accepted Stage25/26 oracles and probes remained byte-identical. No main, merge, release, or publication action occurred.

**Decision:** Stage27 / PATCH13_SHORT_REJECTION is ACCEPTED on exact implementation SHA `599f0f5a6f80be866b9164ab64fb1331ec537a47`.

**NEXT:** Stage28 / DISCOVERY14_WIDE_SELECTION, frozen plan row 28. No Stage29 patch is started by this acceptance record.


## Corrected direction-aware acceptance (2026-12-05)

The live legacy walk makes the high-N shortcut direction-sensitive: step +1 wraps to 1 after K=M-First+1 (rank 1), while step -1 reaches Limit after K=First-Limit (rank N). The corrected maximum K is 85028982417459156745814465758609236204 at scenario 9 / bowl 3 / step +1, expected rank 1. The previous direction-independent rank-N expectation is superseded.

**Decision:** ACCEPTED on exact verification SHA 1008a6f059108d6bd5a1377b16fc6100e7302b7e. Run 47520115177, job 145674320942, artifact 15932449085, SHA256 7a7403b9bb18f6ec41f97f7577dd0ae2a9f786ad436ad7d21426f7bbdb929a6e. Safe 216/216, high 72/72, invalid 216/216, invalid-stream 2/2, zero unexpected. Embedded Stage26 regression PASS.
