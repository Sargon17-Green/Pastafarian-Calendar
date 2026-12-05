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
