# B03 traversal watchdog correction — 2026-12-04

Project: `PC-BRANCH-WAT-SPANISH`  
Branch: `WAT+Español`  
Parent HEAD: `7abdb52e78bca9c8b245229d829159ea1b3a7f11`  
Locked WAT blob: `70267bb5730678f81d6138a2224d6b8d9a193eb8` (unchanged)

## Evidence motivating the QA-only change

Run `46204871823`, job `141165120947`, checked out exact commit `b83ca0a9037e27690b50d1c42793a683e24ae300`. Its uploaded artifact `15287127651` was downloaded and independently checked: 14,292 bytes, SHA-256 `4cc772729a064fb6659c2f3c535ae90d369c00d106c7c41b87af8965bc62491d`, CRC 11/11, identity matches project/branch/SHA/run/attempt.

- Batch 1: completed, 6.663 s.
- Batch 10: completed, 25.448 s.
- Batch 100: watchdog timeout at 60.013 s after 28 traversal records; exit `-9`; peak sampled RSS 56,496,128 bytes versus the 1 GiB cap; stderr empty.
- The per-step measurements imply approximately 207 s for 100 steps. This is a wall-clock watchdog mismatch, not a semantic assertion, WAT trap, or memory-cap failure.

The traversal JS and Python runner blobs are unchanged between the failed run's commit and the current parent. The locked normative WAT source is also unchanged.

## Exact change

Only `tests/run_stage02_b03_native_traversal.py` changes:
- Keep 60 s watchdogs for batches 1 and 10.
- Set a 240 s watchdog for batch 100, based on measured traversal cost.
- Preserve the 1 GiB sampled RSS cap, 256 MiB Node heap, process-group SIGKILL on limit, and receipt fields. The actual watchdog value is recorded per batch.

The existing workflow job timeout is 12 minutes, so the three bounded batches plus setup remain within the job limit.

## Scope

QA harness only. No WAT, oracle, production source, bootstrap, catalog, public API, main, merge, or Stage03 change. A new CI run is intended to test this modified watchdog once; it is not a rerun of the unchanged failed experiment.
