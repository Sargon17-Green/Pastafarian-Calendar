# Stage02 Option B — B07 failure-matrix contract

Date: 2026-12-04  
Project: `PC-BRANCH-WAT-SPANISH`  
Branch: `WAT+Español`  
Scope: QA harness only; no production ABI, bootstrap integration, Stage03, merge, or release.

## B06 prerequisite

The preceding slots-only candidate `OPTION_B_B06_SLOTS_ONLY_V1` passed on tested HEAD `ac6d16c010df152cbe19c17099828345f0dc48f6`: workflow run `47418706021`, job `145341210483`, artifact `15883859150`, ZIP SHA-256 `e68450e0402d2e1d9d39d699ba38a89dbd7dfb7a2c0d7d0d14f0a1a0b1a8d6aa`. Its full weave, all five fields and slot guard zones passed on four boundary cases. Stage02 remained NOT ACCEPTED.

Artifact integrity note: ZIP digest and CRC were independently verified. Of the 22 evidence entries in `SHA256SUMS.txt`, 21 matched; the only stale entry was `summary.json`, written concurrently by workflow `tee`. Its actual SHA-256 is `55a66aaef8246de9e25396b488791319096049e24e7a465c03cd421ca7b77e1b`, while the manifest recorded `62ecc7653ca7607b1d8ae44afad526ca8b83b1eed5423ca6f6a9fb32c394a9dc`. The artifact's outer digest remains correct. The B06 result is not invalidated, but the evidence-manifest race is corrected separately for future runs.

## Measurable B07 contract

The failure matrix distinguishes five classes and verifies that no failure returns a partial or fabricated date:

| Case family | Stimulus | Required classification |
|---|---|---|
| Invalid length | 0, -1, fractional, NaN, Infinity | `INVALID_LENGTH`; reject before memory access |
| Pointer outside memory | Span beyond a one-page memory, then a real out-of-bounds i32 load | `POINTER_OUT_OF_MEMORY`; distinguish from generic trap |
| Resource exhaustion | `memory.grow(1)` on memory with maximum one page | `RESOURCE_EXHAUSTED`; Wasm returns -1, not a trap |
| Explicit trap | `unreachable` instruction | `TRAP`; distinguish from pointer OOM |
| Timeout | Infinite Wasm loop in a child process | `TIMEOUT`; parent watchdog terminates child |

For every failure result the required output is exactly non-success with `date=null`, `fields=null`, and `fabricated_date=false`. No calendar date is constructed or returned by this harness.

### Bounds

- Fixture memory: 1 page (65,536 bytes), maximum 1 page.
- Pointer probe: byte 65,535 with a 4-byte read.
- Timeout control: 500 ms, deliberately scaled for a deterministic harness test.
- Node heap: 64 MiB.
- Runner watchdog: 30 seconds; sampled RSS ceiling for the Node process tree: 1 GiB (not a virtual-address-space limit).
- No public maximum input length is introduced. Length must be a positive safe integer; pointer-plus-length must remain within the supplied memory.

## Interpretation and limits

A B07 PASS establishes only that this isolated QA harness differentiates the five failure classes and suppresses date output on failure. It does **not** prove that the current calendar engine or a future production entrypoint exposes these error classes, and it does not ratify a public error ABI. The synthetic WAT fixture is intentionally separate from `src/` and from the production bootstrap.

`TIMEOUT` is a resource outcome, not a semantic EXPECTED_RED. All stimuli are deliberate harness controls, not claims of defects in production code.

## Remaining gates

B07 may be accepted as a QA gate only after completed Native/CI evidence and artifact verification. B08 dependency/production-entrypoint audit, B09 historical Stage02 provenance, and B10 whole-stage adjudication remain open. Stage02 remains NOT ACCEPTED; Stage03 remains NOT OPENED.
