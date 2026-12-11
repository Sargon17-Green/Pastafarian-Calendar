# QA31DQ — source-bounded alternate path and write-preservation check

**Project:** `PC-BRANCH-BEFUNGE98-KYRGYZ`  
**Date:** 2026-12-07  
**Scope:** bounded source-row path only; no full-program execution, Native, reference run, or CI run.  
**Result:** 8/8 lexical candidates are unique against the frozen 20-input corpus, but 0/8 preserve the relevant write or full state. Do not launch Native for these candidates. Stage1 remains `NOT_ACCEPTED`.

## Question tested

The preceding QA31DP step found eight four-field lexical raw-input variants that route through `(10,20)`. This package continues that exact NEXT: trace the source path from `(10,20)` through `(10,23)` and `(10,26)`, compare the complete dynamic state at the relevant write, and deduplicate against the frozen raw corpus before deciding whether a one-shot Native run is justified.

## Source and evidence pins

- Active QA branch at analysis time: `qa-befunge98-stage1-order-isolation-20261008`
- HEAD at analysis time: `8ff26336cf60567ed053a2b7b20f4b51cf8beeb9`
- Source path: `src/work_counts.b98`
- Exact Git blob: `7418e1ec5fe88fe5c14b75710dea2d5607527f28`
- Baseline raw input (`invalid_big_sign`): `2 10 0 10\n` (`3220313020302031300a`)
- Baseline trace SHA256: `ebe59e9629bf2ee1347cc94ad39726957b6ec83c2f550efad247f8f6269d1ee0

The six source rows used are stored in `source_rows.json`. Rows 5, 8, and 17 are cross-checked against the pinned source projection in QA31DP. Rows 20, 23, and 26 were fetched from the same exact Git blob. This is a row-bounded source extraction, not a fresh full-source byte rehash.

Parent evidence archives, each independently checked for outer SHA256, ZIP CRC, and manifest coverage:

| Archive | SHA256 |
|---|---|
| `QA31DH_20261205_OFFLINE_UNION.zip` | `b48df97c010328c22da9ecd81d7fe8b5bc2bdc403b6b054854a7c86e7700d94e` |
| `QA31DL_20261207_CROSS_MEMORY_ANCESTRY.zip` | `51945a615f33da7cec0bc1f00bcf84b31ce9ffcb11a644153a7e7d36b98ff239` |
| `QA31DM_20261207_EXACT_ROOT_VALUE_REPLAY.zip` | `6860c879dc85d4bc63b51442e33a49242a6017189f65f00041b4b845c3a68f6d` |
| `QA31DN_20261207_LIVE_GENERATED_OPCODE_FRONTIER.zip` | `b6ae00b95abff04152a1253686378ddf68e62b4d5123dc4724188a4a65c86901` |
| `QA31DO_20261207_FIRST_GUARD_ALTERNATE_INGRESS.zip` | `4057aa1968bf286360dbb18f6ca648f871a1a1b9d50d889883072e89f03905f3` |
| `QA31DP_20261207_RAW_BYTE_AND_VERTICAL_SELECTOR.zip` | `37b2ffedf40a3be7e567617ab635ed2084b1590ace530d428389952332de5976` |

## Source-bounded path

For every candidate, the bounded row interpreter derives the same path:

`row 5 -> (10,8) -> row 8 -> (10,17) -> row 17 -> (10,20) -> row 20 -> (10,23) -> row 23 -> (10,26) -> row 26 -> (10,5)`

The corresponding `j` operands are `[0, 0, 61, 61, 0]`. The path reaches the relevant write at `p(152,26)` and then completes the row-26 write/reset sequence before returning to `(10,5)`.

The source-derived write contract at `p(152,26)` is:

- target: `(10 + mem[1,49], 49)`
- value: `mem[2,49]`

The baseline trace has the same-target write value `10`. All eight candidates produce value `1` instead. They also arrive with a cursor one byte earlier and a different stack and memory state.

## Candidate results

All eight are distinct from one another and from all 20 signed raw inputs in the frozen corpus. They are four-field lexical strings; this does **not** establish semantic date validity.

| Offset | Replacement | Raw hex | Raw SHA256 | Write target | Candidate vs baseline value | Cursor candidate vs baseline |
|---:|---|---|---|---|---|---|
| 3 | 9 (TAB) | `3220310920302031300a` | `58285f87ce7ff1f99ffa3e1c4a01a02d2f1069e0f409460fbd5309193b1321cb` | `[11, 49]` | 1 vs 10 | 4 vs 5 |
| 3 | 10 (LF) | `3220310a20302031300a` | `06ae061db0067e62358032a19b24b8d31a95b78633bdb8e8be49f82d7e962bd7` | `[11, 49]` | 1 vs 10 | 4 vs 5 |
| 3 | 13 (CR) | `3220310d20302031300a` | `363c49d1755e8e149d8d3b1f9df8ceb8bed4f4490a6c4ce1fe5112a0556ea046` | `[11, 49]` | 1 vs 10 | 4 vs 5 |
| 3 | 32 (SPACE) | `3220312020302031300a` | `b53bf81fadb857ac3d5ca2e03fae9176372e5c31f8a3e0ab6dcd74634182dc2f` | `[11, 49]` | 1 vs 10 | 4 vs 5 |
| 8 | 9 (TAB) | `3220313020302031090a` | `1cbe1b25ac74eeb0d6fa259e5e0a3029d5753eeb835ee99804075d309d3b5bc2` | `[13, 49]` | 1 vs 10 | 9 vs 10 |
| 8 | 10 (LF) | `32203130203020310a0a` | `13b69b586e8ef986c38e62e70577f7db7c6bab9f60a6c8d872cc1c299db69a20` | `[13, 49]` | 1 vs 10 | 9 vs 10 |
| 8 | 13 (CR) | `32203130203020310d0a` | `98c1c53fd643e353cae2f760ac63228ca9d09ac831be9824358e42b6eafc3a43` | `[13, 49]` | 1 vs 10 | 9 vs 10 |
| 8 | 32 (SPACE) | `3220313020302031200a` | `ca7b4eecbcdfb980ca8191d0b26f1c144bc179fc6b1566c7fc997ee1abd97754` | `[13, 49]` | 1 vs 10 | 9 vs 10 |

Summary:

- Candidate paths analyzed: **8**
- Four-field lexical candidates: **8**
- Unique against frozen 20-input corpus: **8**
- Reach `p(152,26)`: **8**
- Preserve same write value and prior target value: **0**
- Full dynamic state equal at the write: **0**
- Native-eligible candidates: **0**

For offset 3, the candidates write `1` to `[11,49]` instead of the baseline `10`; the cursor is `4` instead of `5`. For offset 8, they write `1` to `[13,49]` instead of the baseline `10`; the cursor is `9` instead of `10`. In both groups the pre-write stack is `[1, target_x, 49]` rather than `[10, target_x, 49]`, and `mem[2,49]` is `1` rather than `10`.

## Reproduction

Requires Python 3.11+ (standard library only), plus the six parent ZIPs above in the same directory as the scripts. The parent archives are not duplicated inside this package; their exact names and SHA256 pins are listed above.

```sh
./run.sh
```

Equivalent commands:

```sh
timeout 40s python3 alternate_path.py . alternate_result.json
timeout 30s python3 independent_review.py . alternate_result.json independent_review.json
```

Both scripts enforce a 768 MiB address-space limit and bounded CPU time. `exit.txt` and `review.exit` record `0`; stdout is retained in `run.log` and `review.log`.

The independent review uses a separate postfix evaluator, independently reconstructs baseline read/write state from the signed trace, checks the full 20-input corpus, verifies all eight route choices and the row-26 write equation, and rejects every candidate at the write/state gate. It is not a second full-program execution.

## Decision and limits

**Do not run Native for these eight candidates.** Their route geometry is real within the selected source rows, but they do not preserve the relevant write or full state. This is not a Stage1 acceptance and not a proof that no other admissible input path exists.

The analysis is intentionally limited to rows 5, 8, 17, 20, 23, and 26, the two baseline input-read snapshots, and the signed 20-input corpus. It does not establish global reachability, global exclusion, or semantic validity. No production source was changed; no Native/reference/CI execution was launched; no Stage2, main, merge, or release action is authorized.

**NEXT:** continue source-only search for a distinct admissible, nonduplicate input path that preserves both the complete state and `p(152,26)` write. Only a candidate passing those gates can justify a one-shot Native run. Separately retain the unresolved south-ingress (`|` at `(951,1336)`) source/memory/scan replay as an open QA question.

## Stored evidence artifact

Complete reproducible package, including full result JSON, logs, exit codes, source rows, and checksums: `/Befunge_QA_Artifacts/QA31DQ_20261207_SOURCE_BOUNDED_ALTERNATE_PATH.zip` (SHA256 `b7d2e7a1979fa211a7f421349d9d42f8f99d8400474b5759e8e6eaa444aea289`).
