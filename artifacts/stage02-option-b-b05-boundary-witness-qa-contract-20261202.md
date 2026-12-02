# Stage02 B05 — Native anchor and directional year-boundary QA contract

- Project: PC-BRANCH-WAT-SPANISH
- Branch: WAT+Español
- Date: 2026-12-02
- Scope: temporary Option B QA module only; immutable normative WAT and production sources remain unchanged.

## Locked input and independent oracle

- Work day: absolute Rata Die -15055671.
- Anchor year: 5000.
- Independent oracle: tests/stage02_b03_signed_year_oracle.py, arbitrary-precision Python implementation derived from the pinned Scroll tables; no WAT imports or fixtures.
- Native candidate: source-fresh WAT copy with Option B local-limb residue adapter and call-site instrumentation. The original source blob remains 70267bb5730678f81d6138a2224d6b8d9a193eb8.

The anchor oracle record is fixed at year 5000, opening index -4, closing index 4, opening day -15057703, closing day -15053459, length 4244. Native must export and match this record through wide_year5000, comparing all five record fields (year number, opening index, closing index, opening day, closing day).

## Directional transitions

- Previous direction: seal 12, from source years 1 and 0, yielding years 0 and -1.
- Forward direction: seal 11, from source years 1, 0, and -1, yielding years 2, 1, and 0.
- For every transition, Native must match the independently enumerated target across all five fields and verify the shared boundary:
  - previous: target close index/day equals source open index/day;
  - forward: target open index/day equals source close index/day.
- Candidate count, 1-based rank, seal, minimum six gate gaps, and year length 252..5778 are retained in the oracle evidence.
- Forward and backward same-target-year overlaps are reported separately as diagnostics. Equality is not required; no inverse law or new navigation rule is introduced.

## Interval witnesses

For the anchor and every source/target record used in the directional transitions, test the six absolute-day witnesses:

| Witness | Day | Expected membership in (open, close] |
|---|---|---:|
| open-1 | open_day - 1 | false |
| open | open_day | false |
| open+1 | open_day + 1 | true |
| close-1 | close_day - 1 | true |
| close | close_day | true |
| close+1 | close_day + 1 | false |

The same witness set is applied to both directional outputs even when their year numbers overlap. No boundary is inferred from an inverse transition.

## Execution limits and acceptance boundary

- WABT compile and validation must pass.
- Native Node WebAssembly execution: 300-second watchdog, Node heap cap 256 MiB, sampled process RSS ceiling 1 GiB.
- Preserve exact project, branch, HEAD, immutable source blobs, run/attempt, WASM, oracle, stdout/stderr, and SHA-256 receipts.
- This is B05 focused QA evidence only. It does not accept B03, B06, Stage02, production integration, public ABI, SAVE(M), Stage03, main, merge, or release.
