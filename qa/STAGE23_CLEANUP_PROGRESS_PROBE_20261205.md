# Stage23 cleanup-progress probe

Date: 2026-12-05  
Project: PC-BRANCH-FALSE-ARABIC / FALSE+العربية  
Classification: QA-only Native diagnostic; not a Stage23 acceptance gate.

## Why this probe exists

The 2026-12-04 pre-cleanup diagnostic reached the final heap-output marker and entered the existing cleanup loop, but exhausted its 600-second watchdog before the loop-end marker. The full MIN/MAX fixture is expensive to construct. This probe isolates only the cleanup phase; it does not rerun the pair or repeat the full differential fixture. It is invoked as a reusable workflow by the existing canonical-names-lock workflow, gated to this branch and the commit marker [false-arabic-cleanup-progress].

## Frozen baseline and independent expected count

The previous successful exact interleaving Native diagnostic (not Stage23 acceptance) is:

- Run: 46190011117
- Job: 141118427437 (native / interleaving)
- Artifact: 15281421470
- Artifact ZIP SHA-256: b25a63ef974f01a4591258e6cced31b199b1e8788cbe38ae9c7b497ef1fdc656
- Exact full-program SHA-256: b02b8d24649189785874b463e000a98479c360cd6dafee9542d2b57b4ec93b38
- Source lock: 422874de123623dc262eecc80e3624fc9f02c281
- Runtime: eb3135565a8670cced3f6bbca4dbf7b014c45634
- Native exit: 0; elapsed: 569.238 seconds
- Receipt classification: diagnostic_only=true; stage_acceptance=false
- Emitted heap bits (LSB first): 000100010101101100111011001
- Independent integer decode of those bits: 81,582,728

The probe reconstructs the original full program from the frozen source lock and same-branch interleaving transformation, then requires the reconstructed program hash to equal the prior successful diagnostic program hash above. It also checks the 55-pair corpus and extended-oracle hashes. It does not execute that reconstructed program.


The prior successful diagnostic's first complete stdout sample was observed at 465.195 seconds and process exit at 569.238 seconds, leaving 104.043 seconds after that output marker. This is not a separately instrumented cleanup duration.

The later pre-cleanup diagnostic (run 47435189775) used the same source lock, runtime pin, original full-program SHA-256, 183 assertions, and original runtime binary SHA-256 a514687e12a8b400a678319b019edd59d98aa82ec3f41303ed67c3f2e78e2c0f. Its diagnostic program differed only by the verified marker-only overlay. It reached cleanup begin at 518.731 seconds and was killed at 600.045 seconds, with 81.314 seconds between cleanup begin and process termination.

The cleanup-only probe took 111.988 seconds with a test-only drop counter/progress patch. These timings are from separate runs and must not be added as if they were one measured full-process duration. The sum 518.731 + 111.988 = 630.719 seconds is indicative only. The earlier successful diagnostic completed in 569.238 seconds, demonstrating substantial run-to-run timing variation. The evidence shows that the cleanup loop completes from the cleanup-equivalent state and that the 600-second budget is sensitive to full-path timing; it does not establish the exact total duration of the timed-out run, nor does it accept the pair or Stage23.

## Why the isolated state is cleanup-equivalent

The exact final loop is:

`[z;0>][%z;1-z:]#`

Pinned runtime inspection establishes:

1. `%` dispatches to `stack_drop()`.
2. `stack_drop()` calls `pop()`, which decrements stack depth by exactly one. Its returned token is discarded.
3. The interpreter config has `log_stack = NULL`; `slog()` returns without inspecting token payload.
4. `#` repeatedly executes the condition and then the body until the condition is false.
5. The body therefore performs exactly one stack drop and one decrement of register `z` per iteration.

The prior exact full-fixture run emitted `z = 81,582,728` and exited successfully after the runtime's final `stack_empty()` check. That proves the real cleanup entry depth was also 81,582,728: the loop dropped exactly that many cells and the runtime observed an empty stack.

The isolated probe constructs that cleanup-relevant state directly:
- one contiguous allocation of exactly 81,582,728 pinned-runtime `struct token` entries;
- exact stack depth 81,582,728;
- register `z = 81,582,728`;
- valid zero-valued `tokNumber` entries (enum value zero);
- the same pinned interpreter, exact loop text, `stack_drop()`, and final empty-stack check.

Token payload is not read by this cleanup path, so the values stored in those entries do not affect the loop's behavior. The only QA runtime additions are the seed hook, a drop counter, progress messages on stderr, and a final count report. The original interpreter loop and production source lock are unchanged. The runtime patch is generated into the evidence directory and hashed; it is not committed to the upstream runtime or production sources.

A three-cell control run must pass before the 81,582,728-cell Native probe is allowed to start.

## Measurable contract

- Input: exact cleanup loop above, with the state-equivalent seeded stack and `z` register.
- Expected drop count: exactly 81,582,728.
- Independent oracle: accepted Native receipt/output bits and exact original full-program hash.
- Progress: stderr markers every 10,000,000 drops, plus the final exact count.
- Output: begin marker, successful `z == 0` assertion, end marker, then runtime final depth 0.
- Resource limits: one Native process, 600-second watchdog, 2 GiB address-space limit, core dumps disabled, process-group kill on timeout.
- No full-pair rerun, no retained-heap double-full test, no Stage24, no main, merge, release, or production promotion.

## Interpretation

A successful probe establishes only that the exact cleanup loop completes from a cleanup-equivalent 81,582,728-cell state under the stated limits, and provides its duration/progress profile. It does not accept Stage23, replace the missing matrix cells, or establish full Stage23 acceptance. A timeout or mismatch remains diagnostic evidence only; do not rerun the same probe without a new datum.
