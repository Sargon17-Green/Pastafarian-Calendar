# QA31CY v4 nested-dispatch contract

Project: PC-BRANCH-BEFUNGE98-KYRGYZ  
Scope: QA-only telemetry and independent audit. No production source change, merge, main update, release, or Stage1 acceptance.

## Pins and input domain

- Production source blob: 560d6aa5807a7f766213a33835cce85eab0fa40c
- PyFunge runtime archive SHA-256: e72d8beec82082134a752c9e23f131092bf1fe9e0f39d2c20c9de25bfbcfd4ac
- Corpus: 64 owner-intervention cases followed by 17 diverse-geometry cases (81 total).
- Execution: 9 shards × 9 cases; each case has a 50-second watchdog.
- Native container: Linux, 1 GiB memory, 1 CPU, 128 PIDs, network disabled. Docker/cgroup preflight is mandatory.

## v4 trace schema

Each JSONL row is:
[tick, pre_state, fetched_opcode, v3_1_events, post_state, dispatches]

The first five fields retain the v3.1 event stream unchanged. dispatches contains the root k/; dispatches and every nested command reached beneath them, avoiding full-stack snapshots for every ordinary top-level instruction.

Each dispatch record contains:
- id, op, kind
- parent_id, parent_iteration (zero-based for a direct child of k)
- depth
- entry_order, exit_order
- entry_state, entry_frames
- exit_state, exit_frames
- exit_status

Stack frames are serialized bottom-to-top; the last frame is TOSS. Every recorded nested dispatch has complete TOSS and SOSS snapshots at entry and exit. The parent k has the same full snapshots. The legacy v3.1 command/return, gate, mutation, scan, bounds, and event-count checks remain active.

## Independent oracle and fail-closed boundary

The independent oracle receives the source-derived sparse memory and current bounds/dirty flag from the audit core at the beginning of each k row. It independently replays:
1. The k count pop, queue/invert behavior, and iteration cap (absolute count ≤ 1024).
2. The look-ahead walk, comment/string handling, scans, wraps, and bounds at every walk boundary.
3. The selected opcode from memory, not from the dispatch receipt.
4. Every executed iteration, including parent iteration index, local stack-value/root transition, and final k/outer-walk state.

The runtime command registry is a static reconstruction from the pinned PyFunge 0.5-rc2 Semantics.register declarations, not a receipt field. Unknown/unregistered commands produce no nested call; a registered but unsupported nested opcode rejects the audit. Recursive k, nested parents other than k, stack-stack mutations, and unsupported dispatch kinds reject. The supported model is deliberately not a full PyFunge implementation.

## Required checks

- Preserve all v3.1 core, conditional, gate-receipt, source, runtime, and trace-hash checks.
- Validate unique dispatch IDs, well-nested entry/exit order, parent IDs, depth, and zero-based parent iteration sequence.
- Compare independent target opcode, iteration count, each nested entry/exit state, every stack frame, all walk/scan/normalize events, bounds, k post-command state, and final successor.
- Run positive and hostile regression controls before the new Native execution.
- Reconcile all 81 receipts and audits: exactly 64 owner and 17 geometry cases, no missing or duplicate index, no unsupported opcode, no Stage1 PASS.
- Stage1 remains NOT_ACCEPTED until the original full 55-gate acceptance contract is satisfied.