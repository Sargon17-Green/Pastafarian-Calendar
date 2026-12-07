# QA31DR — source-bounded search and south-ingress replay

Date: 2026-12-07  
Project: `PC-BRANCH-BEFUNGE98-KYRGYZ`  
Branch: `qa-befunge98-stage1-order-isolation-20261008`  
Parent HEAD: `a4a49701e360c93ba346ce10fb9f024aad715ef4`  
Production source blob: `7418e1ec5fe88fe5c14b75710dea2d5607527f28`

## Classification

QA-only source/memory/trace analysis. No production source change, Native execution, CI run, merge, or Stage1 acceptance.

## South ingress: resolved in the frozen trace corpus

The source at x=951 has y=1334 `0`, y=1335 `|`, y=1336 `]`, y=1337 `^`. The adjacent guard expression at y=1335 is `g 1 - |`; the value read by `g` comes from memory [3,1690].

The archived PyFunge runtime source confirms:
- `|` selects north for nonzero TOSS and south for zero.
- After the command, `walk` advances and `scanwhile(...,32)` skips spaces only.
- `]` (ASCII 93) is not skipped; it executes and turns south `[0,1]` to west `[-1,0]`.

Across 20 receipt-verified traces there are 18 visits to this selector: 7 south and 11 north. In every south case, `p` at (292,1430) writes 1 to [3,1690], `g` at (954,1335) reads 1, the following `1` and `-` produce TOSS 0, and the next executed opcode is `]` at (951,1336).

South cases:
- `complete_lf`: selector tick 16827; `]` tick 16828
- `foundation_cross`: 21867; `]` 21868
- `foundation_neighbor_forward`: 21867; `]` 21868
- `foundation_neighbor_reverse`: 21867; `]` 21868
- `invalid_zero_sign`: 10107; `]` 10108
- `mixed_small`: 10107; `]` 10108
- `negative_positive`: 23547; `]` 23548

The remaining 11 selector visits are nonzero and go north to (951,1334), where `0` executes. Thus the previous QA31DP examples from `invalid_big_sign` and `large_values` established north ingress only; they did not establish that south ingress was impossible.

## Expanded source-bounded candidate search

The exact source byte table was checked for all 256 byte values. Only TAB (9), LF (10), CR (13), and SPACE (32) make the row17 branch enter row20. Those four replacement bytes were tested at every recorded non-EOF `~` at (13,5) across all 20 traces.

| Measure | Result |
|---|---:|
| Trace instruction ticks | 738,071 |
| Row5 input reads | 343 |
| One-byte replacement trials | 1,297 |
| Trials reaching `p` at (152,26) | 993 |
| Trials exiting before that write | 304 |
| Distinct successful candidate raw inputs | 989 |
| Four-field/sign-admissible unique nonduplicates vs frozen 20 | 272 |
| Same p target/value/default-cell write but memory differs | 204 |
| p write differs | 68 |
| Modeled-state-equivalent candidates | **0** |
| Native candidates | **0** |

The modeled state screen compares IP position/delta, TOSS, input cursor, mode flags, and all known non-default memory cells. It is a necessary-condition screen rather than a second complete VM interpreter; it does not independently replay SOSS/bounds/rectangle bookkeeping. Every admissible candidate already differs in the compared memory state or the target write, so none can satisfy the stronger full-state requirement.

Deduplication is limited to the 20 exact raw inputs in QA31DH; no global historical-corpus uniqueness claim is made. This search covers one-byte whitespace substitutions at every recorded row5 read, not coordinated multi-byte prefix changes.

## Evidence artifact

Library path: `/Befunge_QA_Artifacts/QA31DR_20261207_SOURCE_SEARCH_SOUTH_INGRESS.zip`  
Library file ID: `libfile_fd9fd11affd88191bae04b4973d3e06b`  
SHA-256: `6fb7a0d05630d3e384fa6f2d0603ecac30db1c17aa441c9d0911c5bdc6619796`  
Size: 108,962 bytes; ZIP CRC PASS; manifest 13/13 PASS after Library readback.

The archive contains the bounded audit and streaming review scripts, exact source excerpts and QA31DQ dependency, full candidate-trial JSON, south-ingress replay, logs, and SHA256SUMS. The review PASS is evidence-integrity validation only, not Native/CI/Stage1 acceptance.

## NEXT

Continue with a bounded multi-byte/prefix search that recomputes pre-read memory from source instead of reusing a baseline snapshot after changing earlier bytes. Require a candidate preserving the modeled state and p target/value before performing the broader historical-corpus duplicate check. No Native run is authorized by this result.

Stage1 remains `NOT_ACCEPTED`.
