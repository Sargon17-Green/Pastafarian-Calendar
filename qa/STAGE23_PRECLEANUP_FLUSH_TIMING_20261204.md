# Stage23 pre-cleanup stdout-visibility and timing diagnostic

Date: 2026-12-04  
Project: PC-BRANCH-FALSE-ARABIC / FALSE+العربية  
Classification: QA-only diagnostic; not an acceptance gate.

## Purpose

Measure when the exact final-output marker becomes visible on stdout relative to the existing heap-cleanup loop and process exit. The prior accepted unbuffered interleaving run showed a substantial interval between complete numeric output and process exit, but did not place explicit markers around cleanup.

## Frozen contract

- Input: signed-64 MIN/MAX pair at corpus index 1, generated from the same-branch independent 55-pair corpus.
- Fixture: reuse the same-branch replay-preparation interleaving transformation, not a newly designed algorithm or another branch's fixture.
- Original interleaving program SHA-256 must equal b02b8d24649189785874b463e000a98479c360cd6dafee9542d2b57b4ec93b38; expected heap is 81,582,728 cells.
- Source lock: 422874de123623dc262eecc80e3624fc9f02c281. Runtime: eb3135565a8670cced3f6bbca4dbf7b014c45634.
- Diagnostic-only mutation: insert three string-output markers immediately before final heap output, immediately before the existing cleanup loop, and immediately after that loop. Removing those exact insertions must reproduce the original interleaving fixture byte-for-byte.
- stdout: run through stdbuf -o0 after a bounded unbuffered-output preflight. Capture marker-observation times, process-alive state, stdout byte positions, CPU ticks, RSS and VM samples.
- Limits: one full Native diagnostic process, 600-second watchdog, 2 GiB address-space cap, no core dump. Process-group kill on timeout.

## Measurements

Record:
1. pre-output marker to S23_FULL_PATH_OK;
2. final-output marker to cleanup-begin marker;
3. cleanup-loop duration;
4. cleanup-end marker to process exit;
5. full-output marker to process exit;
6. marker visibility while the process is still alive, plus sampled CPU/RSS/VM.

Marker times are pipe-observation times with a maximum 200 ms selector wait; they are not claims about an internal C-library fflush call. If output is still buffered and several markers arrive together, the receipt must show that rather than infer a cleanup duration.

## Safety and interpretation

This workflow changes no production source, runtime, Stage23 acceptance predicate, timeout, memory cap, or prior evidence. It runs only one QA-only diagnostic fixture. A diagnostic PASS is not a Native PASS for a missing corpus cell and cannot accept Stage23. No retained double-full execution, Stage24, main, merge, release, or production promotion is included. Do not rerun automatically after timeout or failure; inspect the complete artifact first.
