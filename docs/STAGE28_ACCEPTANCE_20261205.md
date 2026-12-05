# Stage28 / DISCOVERY14_WIDE_SELECTION — acceptance record

Date: 2026-12-05

## Frozen scope and exact SHA

- Frozen plan: docs/CALENDAR_55_STAGES.csv at 0c2bad7393f4d66b77f884520f8ab6f5025feedd, row 28.
- Branch: Object-Pascal+Português.
- Implementation and verification SHA: 715b6eb99973bdcb6fa393ffb1c0c279ceca88d3.
- Parent: b4fbf66bca593d47d129e6392385396a968d99ab.
- Tree: 48c6a59392b6b30f0c8f1d6e99eec2a834568a4f.
- Scope guard: exact five Stage28 contract/oracle/probe/runner/workflow paths; no production source, BigInt, NormativeOracle, or accepted Stage20/23/25/27 oracle/probe changes.

## Exact-SHA Native and expected RED

GitHub Actions run 47516356414, job 145662672388, completed SUCCESS on exact SHA 715b6eb99973bdcb6fa393ffb1c0c279ceca88d3, branch Object-Pascal+Português, FPC 3.2.2.

- Native normal mode exit 0.
- 12 scenarios, 72/72 production-vs-legacy AskBowl stream comparisons.
- 144/144 safe wide-selection queries: N=M+1 and N=M^2.
- 216/216 invalid-domain checks: N=0, -1, and M raised ERangeError.
- Independent high-N oracle: 37/72 streams require legacy rejection.
- Maximum legacy iteration count: 28940942851610455419556242392158413431049767479421910429339904078743150264322, scenario 9 / bowl 3 / DirectionStep +1.
- The selected live legacy call ran only under a 2-second watchdog, emitted the exact entry marker, exited 124 as expected, and emitted no completion marker. No unbounded loop was run.

## Independent Python-integer recalculation

A separate recalculation from the artifact's frozen Stage20 input/canonical files independently reconstructed all 72 AskBowl streams, all 144 safe ranks, all 216 invalid checks, and all 72 high-N Wide/Limit/K values. Result: 144/144 safe, 216/216 invalid, 72/72 high-N rows exact, 37/72 expected rejections, zero mismatches. The maximum K and scenario/bowl/direction matched the contract exactly.

## Required regressions on exact SHA

- Stage01 Native: run 47516356387, job 145662672315, completed SUCCESS on the same SHA. Thirty exit markers were all zero; static UTF-8 7/7 and dynamic UTF-8 12/12. Artifact 15930872650, 4,051 bytes, SHA-256 960eaf43e7c63dfc1cd90f1a08b0135147141dc7ccbbfc174e97675956c072b0; ZIP CRC and strict UTF-8 passed.
- Canonical Names Lock: run 47516356390, job 145662672079, completed SUCCESS on the same SHA. No artifact was emitted by this workflow.

## Stage28 artifact integrity

Artifact 15930947406, 394,573 bytes. GitHub artifact metadata digest, uploader log digest, and independently computed outer ZIP SHA-256 match: 0facd66ebbd05190660473440829b99d9c61daba65c87d62e5df3463d2123593.

- Outer ZIP: 29 members, CRC PASS.
- Manifest: 27/27 entries verified; manifest SHA-256 1aa19dcbb0d7a0c1be65303bc63f53a3154a997bf9fafc8df8bf8519310f2c5b.
- Inner bundle: 25 members, CRC PASS, strict UTF-8 PASS.
- Artifact source SHA, tree SHA, and parent SHA match the exact GitHub run and baseline.

## Pending user execution audit

All pages of /Pending_User_Execution were enumerated. The only Object-Pascal package found was Stage14 CI trigger V006, pinned to old base SHA 265f72e6e298b728a2c2794394c842c969f98615. Its ZIP and PS1 SHA sidecars matched the actual bytes. It is not a Stage28 package and no replacement V007 package was present; it was retained, not trashed. Stage28 required no user-side execution package.

**Decision:** Stage28 / DISCOVERY14_WIDE_SELECTION is ACCEPTED on exact SHA 715b6eb99973bdcb6fa393ffb1c0c279ceca88d3.

**NEXT:** Stage29 / PATCH14_WIDE_SELECTION, frozen plan row 29. The production patch has not yet started.


## Corrected direction-aware acceptance (2026-12-05)

For Wide>Limit, step +1 wraps to 1 after K=Space-Wide+1 and returns rank 1; step -1 reaches Limit after K=Wide-Limit and returns rank N. Correct maximum K is 14466931696945930991609869266072424949561160579677309156139393381469893165058 at scenario 9 / bowl 3 / step +1, expected rank 1. The previous rank-N expectation for all rejected directions is superseded.

**Decision:** ACCEPTED on exact verification SHA 1008a6f059108d6bd5a1377b16fc6100e7302b7e. Run 47520115168, job 145674320610, artifact 15932339121, SHA256 5f0ea20874405d143bb5fdad018675214d393dbae9d2c89be58b23807e8d442a. Safe 144/144, invalid 216/216, high expected 72/72, 37/72 rejections, watchdog timeout exit 124, zero mismatches.
