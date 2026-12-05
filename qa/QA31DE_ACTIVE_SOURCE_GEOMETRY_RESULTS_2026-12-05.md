# QA31DE — Active-source geometry results

Date: 2026-12-05  
Run: 47506794346; job: 145632795445; conclusion: SUCCESS.  
Artifact: 15926868795, 6,100,957 bytes, SHA-256 491f24802cf9bae0280ff334248ffb668b8d1e286742dd745b2edc46c0f1b6a6. ZIP CRC passed; 160/160 internal SHA256SUMS entries independently verified.

## Functional and trace results

- 9 active-source candidate Native executions; 8 valid and 1 invalid.
- 24 independent Native reference executions; all eight valid outputs match exactly.
- Total candidate trace length: 437,714 steps.
- Independent Python 3 trace auditor: PASS.
- No rerun of QA31CT, QA31CZ, or the prior 11-valid/4-invalid active-source output corpus.

## Full-program geometry

| Metric | Result |
|---|---:|
| Unique coordinates | 12,522 |
| Directed edges | 12,531 |
| Direction vectors | 271 |
| Cross-input forks | 11 |
| Cross-input joins | 9 |
| Cross-input dual nodes | 3 |
| Route fingerprints | 6 |
| Changed code writes later executed | 164 |

The 164 later-executed changed writes affect three dynamic code cells: (1500,1750) received 73 v and 9 > writes; (1020,1046) received 58 > and 15 v writes; (1500,1860) received 8 v and 1 > writes. A single ( was written to (47,1703) in the large-value trace but was not subsequently executed. No t or ) writes occurred.

## Arithmetic-handoff frontier metrics

The existing frontier contract begins at the exact Native handoff state (5,0) with direction (1,0). Recomputed on that same boundary, the nine-case subset has:

- Cross-input arithmetic forks 9, joins 8, dual nodes 3.
- Six distinct (arithmetic_steps, arithmetic_unique_coordinates) route fingerprints.
- All nine cases have at least two changed executable-cell re-executions, p>1, g>1, x>30, and one within-run merge/fork node.
- Watched arithmetic opcode totals: r=6, w=9, underscore=4, {=5, }=5, u=5, [=12, ]=6, |=9, j=6, k=9. t=0; ( and )=0.

This is a nine-case subset, not the exact required 17-case frontier. It has only 8 valid cases plus an extra invalid-sign-3 case; it does not yet establish the required 14-valid/3-invalid corpus, 11 dual-node cases, or the total r/w/underscore/stack-stack thresholds. t is deferred and fingerprints are unavailable under the current disable_fprint execution boundary; neither is a frontier acceptance requirement.

## Next bounded step

QA31DF completes the exact 17-case active-source corpus by reusing the eight valid QA31DE traces and adding nine new active-source candidate traces for the remaining six valid and three invalid cases. The 42 independent reference outputs are reused from the previously verified QA31DA reference replay artifact; QA31DE reference receipts cross-check the eight reused valid cases. No reference process is rerun. The legacy QA31DA candidate traces are not used as active-source evidence.

Even if the 17-case frontier measures PASS, the full geometric gate remains OPEN and Stage1 remains NOT_ACCEPTED.
