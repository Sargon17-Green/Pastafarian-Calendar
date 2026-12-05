# QA31DE — Active-source finite geometry and trace corpus

Date: 2026-12-05  
Project: PC-BRANCH-BEFUNGE98-KYRGYZ  
Target source: src/work_counts.b98; Git blob 7418e1ec5fe88fe5c14b75710dea2d5607527f28; SHA-256 a59c1066843abfde9b059e9ec62b2c9daf0483f116095bbd78c19cf28ab59137.

## Why this is the next independent gate

The completed Stage 1 Native regression run 47420387943/job 145347057643 contains 421 Native invocations. Its active src/work_counts.b98 fused work-count candidate set is 11 valid inputs plus four invalid inputs. It is output evidence, not a per-step trace corpus.

The separate 17-case native-diverse-geometry run and the SCC/write-audit jobs are pinned to src/interleaved_work_counts.b98, the legacy source. Their geometry results cannot be promoted to active-source geometry acceptance. The opcode-capability job is explicitly test-only; the executed operator-causality job also targets the legacy source.

QA31DD added three active-source traces and proved the EOF->row32->row35 path. QA31DE adds nine distinct four-field inputs to measure active-source route diversity and p/g/code-write behavior without repeating the 11+4 active-source output inputs or any QA31DD raw input.

## Frozen new corpus

Eight valid inputs and one invalid-sign input, all terminated with LF:

| Case | Fields |
|---|---|
| mixed_small | 1 1 0 1 |
| large_127_edge | 0 170141183460469231731687303715884105728 1 170141183460469231731687303715884105727 |
| epoch_forward_one | 0 0 0 1 |
| epoch_reverse_one | 0 1 0 0 |
| recent_anchor_equal | 0 2461319 0 2461319 |
| recent_anchor_next | 0 2461319 0 2461320 |
| foundation_neighbor_forward | 1 15055671 1 15055670 |
| foundation_neighbor_reverse | 1 15055670 1 15055671 |
| invalid_sign_3 | 3 7 0 8 |

The corpus self-test checks uniqueness and excludes the prior active-source 11+4 fused cases and the three QA31DD raw inputs.

## Oracles

- Candidate: pinned active src/work_counts.b98 executed under PyFunge 0.5-rc2 with per-step JSONL trace.
- Eight valid cases: one Native reference/work_counts.b98 execution plus two Native reference/save.b98 executions per case; the concatenated seven-field output must equal the candidate exactly (24 reference invocations).
- Invalid sign 3: independent four-field/sign-domain parser requires exactly seven -1 tokens.
- Physical trace auditor: replays every fetched opcode against the pinned source and p/g memory changes; checks consecutive ticks, p/g operands/addresses/previous values/results/stack effects, x/j transfers, and trace SHA-256.
- Geometry analyzer: per-input and cross-input coordinates, directed edges, directions, route fingerprints, forks/joins, dynamic x vectors, p/g targets, read-after-write and changed-code re-execution. It reports actual executed opcode frontier against the existing required sets.

## Bounds

cgroup v2; one CPU; memory 1 GiB; 128 PIDs; no network; loopback only; 300,000 steps and 220 seconds per candidate; 50 seconds per reference; one 9-candidate run and no automatic retry.

## Acceptance boundary

A successful run establishes finite active-source trace and geometry evidence only. It does not set FULL_FUNCTIONAL_QA_PASS, GEOMETRIC_SPAGHETTI_QA_PASS or Stage1 accepted. Missing executed opcodes or architectural proof remain explicit follow-up gaps. No source/reference mutation, merge, main, tag or release.
