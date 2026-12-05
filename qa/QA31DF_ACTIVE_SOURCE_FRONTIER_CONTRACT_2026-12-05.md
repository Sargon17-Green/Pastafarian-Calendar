# QA31DF — Complete active-source 17-case geometry frontier

Date: 2026-12-05  
Project: PC-BRANCH-BEFUNGE98-KYRGYZ  
Active source: src/work_counts.b98; blob 7418e1ec5fe88fe5c14b75710dea2d5607527f28; SHA-256 a59c1066843abfde9b059e9ec62b2c9daf0483f116095bbd78c19cf28ab59137.

## Objective

Complete the exact 17-case Stage1 Native geometry corpus on the active source, using actual PyFunge step/p/g traces. QA31DE already produced eight valid active-source traces that belong to the required 17-case roster. Reuse those exact traces; add only the nine missing cases. The extra QA31DE invalid-sign-3 trace is retained in its original artifact but excluded from the exact 17-case roster.

The previous 17-case geometry artifact is used only for its independently executed reference outputs and exact case roster. Its legacy candidate traces from src/interleaved_work_counts.b98 are never treated as active-source evidence.

## Provenance and reuse

- QA31DE run 47506794346, artifact 15926868795, digest sha256:491f24802cf9bae0280ff334248ffb668b8d1e286742dd745b2edc46c0f1b6a6. Its internal 160-entry SHA256SUMS is verified before reuse.
- QA31DA run 47420387943, artifact 15886606929, digest sha256:9c88dbb305a9e08b05e2ff4454b402a98e943a72b6454a991136024c4175e082. Only diverse_manifest.json and native_diverse_independent_replay.json are reused. Their verified SHA-256 values are 7a18c84567a6f7e136c136482b82796f902032c4166fa871c68639443cd7a340 and 2deb032c145572f39631e19f70214e4d6f4599a055f9626c738af9b3e4930496. Replay schema: befunge-stage1-diverse-independent-native-replay-v1; 17 records (14 valid, 3 invalid), 42 independent reference invocations; scope QA_ONLY_NOT_STAGE1_ACCEPTANCE and stage1_complete=false.
- The reference replay pins reference/work_counts.b98 blob f941efc793c9eee4accf5d03873f8ed029b16725 and reference/save.b98 blob 7b5e79aa6e2bfb636717cb018a3db6a13fb2bb44, matching the active branch's current pins.
- Eight valid QA31DE candidate traces are reused: mixed_small, large_127_edge mapped to large_values, epoch_forward_one, epoch_reverse_one, recent_anchor_equal, recent_anchor_next, foundation_neighbor_forward, foundation_neighbor_reverse.
- Nine new active-source candidate traces are collected: zero_equal, foundation_cross, forward_short, reverse_short, positive_negative, negative_positive, invalid_zero_sign, invalid_big_sign, invalid_target_zero_sign.
- The 42 Native reference outputs from QA31DA are reused; the 24 QA31DE reference receipts cross-check the eight reused valid traces. No reference process is rerun.

## Exact corpus and acceptance metrics

The assembled roster must be exactly 17 cases: 14 valid and 3 invalid. The independent auditor reproduces the existing frontier measurement boundary: begin arithmetic graph collection at the first actual Native state (5,0) with direction (1,0), count arithmetic-only executed opcodes, and derive cross-input forks/joins from those arithmetic edges.

It checks every existing frontier criterion:
- Each case: at least 2 changed executable-cell writes later re-executed; arithmetic p>1, g>1, x>30; more than 1,000 arithmetic steps.
- Across cases: at least 4 arithmetic forks, 3 joins, and 1 dual fork/join node; at least 11 cases with a within-run merge/fork node; at least 3 route fingerprints.
- Arithmetic opcode totals: r>=11; w>=17 and underscore>=7; each of {,},u>=10; each of [,],|,j,k greater than zero.

The frontier measurement is not Stage1 acceptance. Even if it measures PASS, current_geometry_gate remains OPEN, current_functional_gate remains NOT_INFERRED_FROM_GEOMETRY, FULL_FUNCTIONAL_QA_PASS and GEOMETRIC_SPAGHETTI_QA_PASS remain NO, and Stage1 remains NOT_ACCEPTED.

## Execution bounds

One CPU, 1 GiB memory, 128 PIDs, cgroup v2, network disabled, 300,000 steps and 220 seconds per new candidate. Exactly nine new Native candidate executions; eight traces and 42 reference outputs are reused. No automatic retry, source mutation, reference mutation, merge, main, tag or release.


## Preflight repair record — 2026-12-05

- First QA31DF attempt: run 47508198833, job 145637204238, failed in prior QA31DA verification before any new Native candidate execution; collector exit 1 and independent audit skipped. Artifact 15927861620 SHA-256 f03224900c92d80f86901ff0ea15d522086442515b604cc8749c9f7f98356292.
- The downloaded QA31DA artifact 15886606929 was independently rehashed: outer ZIP SHA-256 9c88dbb305a9e08b05e2ff4454b402a98e943a72b6454a991136024c4175e082; ZIP CRC passed. The two embedded file hashes and replay schema above are measured from the archive, not inferred from prior notes.
- This repair creates a new exact one-shot run on the new parent HEAD; run 47508198833 is not retried.


## Native capture and audit-only repair — 2026-12-05

- Run 47515266012, job 145659268981, on HEAD 4cb56533b7c129f8d992fd3562a38d9c09ddb7c0: one-shot gate PASS; collector exit 0. Exactly nine new active-source Native candidates passed; eight prior active-source traces were reused; 42 independent reference outputs were reused; exact 17-case corpus (14 valid, 3 invalid) assembled. No reference process rerun.
- The first independent audit failed before geometry analysis because the auditor looked for reference_bundle/SHA256SUMS, while the collector intentionally stores the original list as reference_bundle/qa31de_SHA256SUMS and copies only the 24 reused input/stdout/trace files plus the original manifest. This is an audit-path defect, not a candidate or reference mismatch.
- Preserved Native-capture artifact: 15929599297, 9,378,413 bytes, SHA-256 b924c70b6f1eb1ff3d0736e78017e2d593be851f3ec9a606e72317a714998a8f; ZIP CRC passed and all 97 pre-audit SHA256SUMS entries independently verified.
- Audit-only replay consumes that exact artifact and verifies the 24 copied QA31DE files against its original 160-entry manifest. It does not rerun Native candidates or reference processes.

## Audit-only replay protocol

- QA31DF Native-capture artifact 15929599297 is the sole input to the replay audit. The workflow verifies its pinned metadata and all 97 pre-audit SHA256SUMS entries before execution.
- The audit verifies the copied QA31DE manifest and checksum list, then checks the 24 reused input/stdout/trace files against the original 160-entry QA31DE manifest. No Native candidate or reference process is executed in this replay.
- The independent audit is bounded to one CPU, 1 GiB memory, 128 PIDs, no network, and a read-only source/runtime mount.


## Audit-only provenance correction — 2026-12-05

- Audit-only run 47516051837, job 145661731344, downloaded the pinned Native-capture artifact and verified all 97 pre-audit SHA256SUMS entries; Python 3 self-test passed. The independent audit then stopped because it incorrectly required origin_run_id in new QA31DF receipts. New receipts correctly bind to workflow_sha/head; their candidate_origin_run_id is in the 17-case manifest and equals capture run 47515266012.
- Audit artifact 15930732958, size 9,384,231 bytes, SHA-256 ddc65dfcefb629ff7c3b9909a7b3443415ad3b96853472c9418c6e576a7afdaa; ZIP CRC passed. No Native or reference process was executed in run 47516051837.
- The corrected auditor now checks reused QA31DE receipts using origin_run_id/origin_case and original manifest fields, while new QA31DF receipts are bound by workflow_sha, head, branch, and manifest candidate_origin_run_id. It also pins the capture artifact's own metadata. The next run remains audit-only over artifact 15929599297.


## Audit-only manifest field-name correction — 2026-12-05

- Independent comparison of the original QA31DE manifest and all 17 candidate receipts established that the original case fields are candidate_output and raw_hex (not output and input_hex). The audit-only verifier now uses those exact field names and also requires every reused QA31DE case to be marked valid.
- A separate offline check of the 17-case capture artifact confirmed all eight reused cases map to their exact QA31DE origin cases and all nine new receipts bind to workflow_sha/head and manifest candidate_origin_run_id=47515266012. No Native or reference process is rerun by this correction.


## Audit-only typed roster parity repair — 2026-12-05

- Run 47516635025/job 145663527105 failed in mixed_small original manifest/receipt parity after the exact 97-entry capture preflight and selftest succeeded. Artifact 15931434208 (9,384,987 bytes) SHA-256 5811aafaf1cf39de4469cf5e7e3c584e38f988413f5183dc6feee8c6e3473b8e was independently downloaded; ZIP CRC 105/105 and SHA256SUMS 104/104 passed.
- Root cause: JSON manifest fields are lists, whereas CASES fields are tuples. All eight reused original manifest records matched the actual receipt/roster after list/tuple normalization, and all 17 candidate/reference outputs, raw input bytes and compressed trace hashes matched offline. The repaired predicate demands an integer JSON list equal to the contract tuple as a list; self-test includes changed, shortened, boolean, float and tuple inputs. No acceptance threshold is relaxed.
- Also repair the missing-required-opcode diagnostic: required direction operators were not present in WATCHED, so querying its counter falsely reported them missing. Count REQUIRED_EXECUTED separately without changing any thresholds or watched totals.
- Offline read-only spot verification of the 17 preserved gzip traces measured 685789 physical rows, all per-case arithmetic p/g/x and changed executable writes satisfying the minima; 9 forks, 8 joins, 3 dual nodes, 17 dual cases, 11 fingerprints; r=11, w=17, underscore=7, each stack-stack opcode=10. This is not the full independent trace audit nor Stage1 acceptance. Replay remains one-shot audit-only on artifact 15929599297; no Native/reference rerun.
