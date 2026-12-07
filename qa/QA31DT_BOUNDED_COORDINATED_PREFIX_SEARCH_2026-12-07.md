# QA31DT — bounded coordinated prefix search (2026-12-07)

Project: `PC-BRANCH-BEFUNGE98-KYRGYZ`  
Branch: `qa-befunge98-stage1-order-isolation-20261008`  
Parent HEAD: `87488c9879015cd97eb2e0ff4a99d7632a1735fb`  
Active production source: `src/work_counts.b98`, Git blob `7418e1ec5fe88fe5c14b75710dea2d5607527f28` (fetched and verified at the parent HEAD).

## Scope and contract

QA-only offline search. No Native, reference, CI, or production execution/edit.

- Full-input, two-position digit/whitespace swaps at any distance.
- Distinct 3-position permutations (2 digits + 1 whitespace; 1 digit + 2 whitespaces) and 4-position permutations (2 digits + 2 whitespaces) within the first 48 bytes; at least 3 positions must change.
- Preserve input length and byte multiset; retain exactly four decimal fields; first and third fields must be 0 or 1.
- Deduplicate against the 20 exact raw inputs in QA31DH.
- Candidate gate: the `p(152,26)` write immediately after the last changed byte (cursor = last changed offset + 1) must match baseline at that exact cursor in target, value, prior cell, stack/TOSS, delta, all modeled non-default memory, position and fixed mode flags.

The source-row replay begins from the receipt-verified physical pre-read snapshot at the first changed byte. The independent reviewer separately validates signed trace receipts, memory continuity, parser arithmetic/state, and the complete candidate roster; it is not a second full Funge-98 VM.

## Inputs and baseline

QA31DH input archive: 10,204,324 bytes; SHA-256 `b48df97c010328c22da9ecd81d7fe8b5bc2bdc403b6b054854a7c86e7700d94e`; ZIP CRC and manifest valid. It contains 20 signed traces / 738,071 ticks.

Baseline replay: 343/343 input-read states and 75/75 `p(152,26)` states reproduced.

## Results

| Measure | Result |
|---|---:|
| Candidate instances | 4,505 |
| Unique raw candidate strings across cases | 4,411 |
| Hamming distance 2 / 3 / 4 | 43 / 567 / 3,895 |
| Duplicates against frozen 20 | 0 |
| Candidate p at cursor but no baseline p at that cursor | 86 |
| Immediate p value mismatch (target/prior cell equal) | 1,974 |
| No immediate p write | 1,758 |
| Same target/value/prior-cell write but different modeled state | 687 |
| Immediate full-state matches | **0** |
| Later exact reconvergence | 0 |
| Source-model unknowns | 0 |

All 687 same-write/state-different cases differ in memory; stack and delta match. All 1,974 value-mismatch cases have the same target and prior cell as the baseline event. All candidate source runs reached EOF.

Independent review: **PASS**. It revalidated nested signed trace archives and memory continuity, matched all 343 read snapshots and 75 baseline p states, independently re-enumerated all 4,505 candidates, and checked 5,693 source-row p events against the arithmetic parser model. No immediate arithmetic-predicted p event was absent from the source-row replay.

## Limits and disposition

The coordinated prefix is limited to 48 bytes and at most four changed positions. This is not exhaustive over all same-length inputs or a global Stage1 proof. Historical deduplication covers only the frozen 20 QA31DH inputs. Since no candidate passed the immediate full-state gate, no broader historical-corpus scan and no Native run were warranted.

Resource limits: 768 MiB address space; 60/65 CPU seconds; 75-second external timeout. Recorded primary elapsed time 35.101 seconds; peak sampled RSS 134,948 KiB. The complete primary result JSON was emitted after all in-script assertions, but the outer execution call timed out before the shell exit receipt was captured; this limitation is preserved in the artifact. Independent review exit code 0; result-file validation exit code 0.

Artifact: `/Befunge_QA_Artifacts/QA31DT_20261207_COORDINATED_PREFIX_SEARCH.zip`  
Artifact SHA-256: `d25bd25ccc0047699d1590951fcdf42e5af9be40199a09ea5c11d20433a080df`  
Library readback: byte-identical; ZIP CRC and internal SHA256SUMS manifest PASS (19 members).

Native/reference/CI runs: 0. Production changes: 0. Stage1 remains `NOT_ACCEPTED`. No main/merge/release.

## NEXT

Continue with a separately bounded 5+-position or non-permutation prefix family, retaining the same immediate changed-read `p(152,26)` full-state gate. If a candidate passes, check the broader historical raw corpus before considering one Native run.
