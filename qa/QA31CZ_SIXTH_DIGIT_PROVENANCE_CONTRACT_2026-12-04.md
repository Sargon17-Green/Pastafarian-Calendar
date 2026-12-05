# QA31CZ — Sixth-digit, two-intervention physical provenance contract
**Date:** 2026-12-04  
**Project:** `PC-BRANCH-BEFUNGE98-KYRGYZ`  
**Branch:** `qa-befunge98-stage1-order-isolation-20261008`

## Purpose and boundary

This is the next bounded Stage 1 evidence gate after the scoped QA31CY V4 reconciliation. It closes one narrow provenance gap: a six-iteration, same-sign weighted route in which the two forced interventions occur at iterations 0 and 5, including the sixth (largest) decimal contribution.

This is **not** a new project stage and is **not** Stage 1 acceptance. It must not modify production source, references, the accepted CV/CW/CX fixtures, or the completed QA31CY V4 evidence. It must not repeat any accepted Native run.

## Frozen inputs and source pins

- Active production entry: `src/work_counts.b98`
- Active source Git blob: `7418e1ec5fe88fe5c14b75710dea2d5607527f28`
- Native helper: `qa/stage1_native_diverse_geometry.py`
- Helper Git blob: `bb626658309627704d0cdd2c162a1bdd16e1ad10`
- Count reference: `reference/work_counts.b98`, Git blob `f941efc793c9eee4accf5d03873f8ed029b16725`
- Save reference: `reference/save.b98`, Git blob `7b5e79aa6e2bfb636717cb018a3db6a13fb2bb44`
- PyFunge runtime archive: SHA-256 `e72d8beec82082134a752c9e23f131092bf1fe9e0f39d2c20c9de25bfbcfd4ac`

The runner must verify all five pins before executing any candidate or reference program. The active source is `src/work_counts.b98`; the historical compatibility source `src/interleaved_work_counts.b98` is not a substitute.

## Four candidate executions

Use two mirrored same-sign inputs. Each input is run twice in a fresh, independent Native program:

| Input | Fields | Six signed weighted contributions | Selected sum (Z; mask 33) |
|---|---|---|---:|
| Positive | `0 909909 0 808808` | `[17, 0, 1700, 17000, 0, 1700000]` | (+1,700,017) |
| Negative | `1 909909 1 808808` | `[-17, 0, -1700, -17000, 0, -1700000]` | (-1,700,017) |

For each input:
1. **Healthy:** no forced intervention; mask `0`.
2. **Forced:** flip only the just-written gate arrow at iterations `0` and `5`; mask `33 = (1<<0) | (1<<5)`.

Total: 4 fresh candidate Native executions, 24 ordered digit crossings, and exactly 8 Native reference invocations:
- 3 per healthy input: one `reference/work_counts.b98` run and two independent `reference/save.b98` runs.
- 1 per forced input: one `reference/work_counts.b98` run for the counterfactual count fields; the two SAVE fields must remain identical to the healthy run.

No Python arithmetic may replace the Native references. Python may independently recompute the stated arithmetic deltas as a second oracle.

## Expected causal arithmetic

Let (Z) be the signed sum of the two mask-selected contributions (indices 0 and 5); the signed total of all six is ±1,718,717, not ±1,700,017. Flipping the selected arms at iterations 0 and 5 must produce the seven-field output delta:

[
[-2Z, -2Z, 0, -4Z, 0, 0, 0]
]

The forced output's first five fields must match the independent Native count reference for the corresponding counterfactual fields. The final two SAVE fields must match the healthy reference exactly. The collector and auditor must independently recompute this delta from the mask-selected contributions within the six recorded contributions; hard-coded output equality alone is insufficient.

## Physical landmarks and intervention

Coordinates are pinned from the existing active-source gate contract:

- `ENTER=(959,1050)`
- `GATE=(1020,1046)`
- `PLUS=(1021,1046)`
- `MINUS=(1020,1047)`
- `JOIN=(961,1050)`
- `INC=(43,1702)`
- `SUM=(53,1704)`

For every one of the 24 crossings, preserve and independently verify the ordered chain:

`ENTER → real program p-write to GATE → pre-hook arrow → optional synthetic gate write → actual GATE fetch → selected PLUS/MINUS arm → JOIN`

The pre-hook arrow and actually executed opcode are separate fields. The hook may change only the just-written arrow at the selected fetches; it must not mutate the stack, source file, any other memory cell, or the program's other instructions.

The audit must establish the real last writer of `GATE` (tick, source IP, opcode, value), the previous value, the synthetic intervention (if any), the actual fetched opcode, and the subsequent physical IP. A synthetic hook write is never counted as a program `p` write.

## Required trace and independent audit

The Python 2.7 collector must preserve a complete physical step stream from first IP to halt. Every row must include:
- consecutive tick;
- pre-step IP position, direction vector, offset and modes;
- pre-hook memory arrow and actual executed opcode;
- stack snapshots at the relevant transitions;
- post-step IP state;
- every real `p` and `g` event, including address, value, previous value, tick and source opcode/IP;
- separately typed synthetic gate writes;
- `ENTER`, gate write/fetch, arm and `JOIN` records;
- raw input, output, reference receipts, source/runtime pins and exit codes.

The Python 3 auditor must independently:
1. Rebuild the sparse source memory and bounds from the pinned source.
2. Recompute the ordered physical-stream digest and require complete consecutive ticks through halt.
3. Verify each fetched instruction against the source byte or the latest real/synthetic write; reject unaccounted writes and wrong last-writer provenance.
4. Reconcile every real `p`/ `g` operation, stack operands, queue/invert modes, offsets, vectors, underflow, `x` transfer, signed `j` count and normalized intermediate position.
5. Recompute scanner traversal, endpoints and wrap transitions using integer ray/rectangle geometry.
6. Verify all 24 ordered `ENTER/write/fetch/arm/JOIN` chains and exactly the intervention set `{0,5}` for each forced run.
7. Recompute six-iteration sums and the seven-field output deltas; verify healthy Native references, forced count references and unchanged SAVE fields.
8. Reject missing/truncated events, mismatched digests, altered pre-hook or executed opcodes, altered arms, swapped records, wrong joins, unaccounted memory mutations, and changed SAVE fields.

If the interpreter trace cannot establish a required edge, the report must say **UNPROVEN**; it must not infer PASS.

## Resource bounds and execution order

- Candidate: at most 300,000 physical steps and 220 seconds per run.
- Each Native reference invocation: at most 50 seconds.
- Whole bounded run: at most 1,200 seconds.
- Container: 1 CPU, 1 GiB memory, 128 PIDs, no network; source and runtime archive mounted read-only.\n- Before any Native execution, read back cgroup v2 and network state and require `cpu.max=100000 100000`, `memory.max=1073741824`, `pids.max=128`, and zero IPv4/IPv6 usable default routes and only the loopback network interface. The IPv6 parser may disregard only a loopback ::/0 unreachable sentinel with zero next hop, maximum metric, RTF_REJECT set and RTF_UP clear; all other default rows remain disqualifying. Record these effective values in each candidate receipt and the run summary; Docker command-line flags alone are not sufficient evidence.\n- The push-triggered workflow runs self-tests only. Native execution is a separate `workflow_dispatch` input, default `false`, and is permitted only after both collector and auditor self-tests pass.
- Run collector self-tests and auditor self-tests before any Native candidate execution.
- Preserve all logs, exit codes, raw traces, receipts and SHA-256 manifests even on failure.
- Run the four candidates once only after the collector and independent auditor are both validated. Do not blind-retry a failed run.

## Acceptance boundary

QA31CZ is accepted only if all four candidate receipts, all eight Native reference receipts, all 24 crossings, all physical-stream audits, all p/g provenance checks, all six-iteration arithmetic checks and all resource/exit gates pass.

This gate does not close the remaining Stage 1 functional, geometric-spaghetti, or global semantic-owner requirements. It does not authorize Stage 2, merge, main, tag, release or publication.