# Stage23 Patch11 — immutable DROP_46 order latch

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH
Date: 2026-12-11
Status: ACCEPTED_NATIVE_PATCH (bounded immutable-latch scope only)

## Exact tested source

- Branch: `refs/heads/Fortran+English`
- Tested commit: `68077a48e3db4c541c4dd9156b877907ef09aeee`
- Tree: `6faaabd0b5b22c0fbe8881c2ef0f9a5d810045b2`
- Parent: `fc30ba50703eab7db80f313933ef39ff6cc206fe`
- Stage23 contract: `test/STAGE23_PATCH11_CONTRACT.md`, blob `f1a72ab1f5c2cb0cf8b31c9a3c38e130e8844cae`
- Stage22 prerequisite: accepted tested SHA `84bd288a3caede29eed9ea0e5504f5d7ce4ccccc`; acceptance blob `9a73644db1aec62b7c489b1b0b9c66dddbb451c2`.
- Scope: capture the accepted DROP_46 permutation once in a private latch and preserve it across twelve post-stirs. No Patch12 successor API, full recurrence, or full Stage01 acceptance is included.

The Stage23 Native preflight verified the exact branch ref and checkout SHA, Stage22 acceptance blob, Stage22 ancestry, unchanged Stage22 source blob and SHA-256, and byte-identical Stage22 prerequisite paths. Remote `git diff --check HEAD^ HEAD` passed.

## Stage23 Native and independent oracle

- Automatic push run: `48672120579`, run 95, attempt 1 — `completed/success`, exact tested SHA.
- Stage23 job: `149615629668` — `completed/success`.
- Artifact: `16469368392`, `fortran-stage23-patch11-68077a48e3db4c541c4dd9156b877907ef09aeee`.
- Downloaded ZIP: 203,201 bytes; SHA-256 `9c09cf3b8ef67fc1ee7dae4c8459d2576d837d08c524e3347a93dbbc9f397cb8`, matching the GitHub API and upload log.
- ZIP CRC: 26/26 members passed. Internal SHA-256 manifest: 25/25 entries independently verified; no missing or mismatched entries.
- Embedded commit and tree match the tested source. The workflow log confirms `refs/heads/Fortran+English` and the exact SHA.
- Compile exits: bounded 0, exhaustive 0. Native exits: bounded 0, exhaustive 0. All compile, Native, and oracle stderr files are empty.
- The workflow used `gfortran`; its exact version was not recorded in the Stage23 artifact.
- Independent oracle self-test: 16/16. Bounded and exhaustive oracle comparisons both passed exact ordered-output comparison.

### Bounded fixture gate

- Both accepted Stage22 fixtures were replayed unchanged: 46 drop writes and 12 post-stir writes per fixture.
- The bounded Native output contains exactly 26 lines.
- Its first 25 lines match the previously accepted Stage22 Native output byte-for-line. Reference artifact: `16339419286`, SHA-256 `4ffd6859e89a47414895b19e7bfee8c0653478ea5f459d161aae35b687b9cacf`, ZIP CRC 25/25, manifest 24/24.
- The only appended line is `PATCH11_LATCH|0`.
- The immutable latch was checked at DROP_46 and after each of twelve post-stirs: 26/26 checks. The wrapped legacy memory still completed 58 writes and ended at STIR_12.
- The six Stage22 expected-red positions remained unchanged: fixture 1 IDs 4,5,6; fixture 2 IDs 1,2,3. Rejection and invalid-query controls were preserved.

### Exhaustive gate

The Native exhaustive output contains 64,081 lines and ends with:

```text
STAGE23_PATCH11_EXHAUSTIVE_PASS|720|41760|9360|56160|51840|7200
```

Exact totals independently confirmed:

- 720/720 DROP_46 permutations
- 41,760/41,760 accepted writes
- 9,360/9,360 immutable-latch checks
- 56,160/56,160 latch-reference queries
- 51,840/51,840 legacy diagnostic divergences
- 7,200/7,200 rejection/reset controls

Under the workflow's per-process 60-second timeout and 512-MiB virtual-memory limit, bounded execution used 0.04 s and 2,648 KiB maximum RSS; exhaustive execution used 0.05 s and 2,504 KiB maximum RSS.

## Regression adjudication

The main automatic push run completed successfully. Its 24 jobs comprise 23 successes and one intentional Stage13 exact-SHA skip. Stage16–Stage22 regression jobs all completed successfully.

| Regression | Job | Artifact | ZIP SHA-256 | ZIP CRC | Manifest |
|---|---:|---:|---|---:|---:|
| Stage16 Discovery08 | 149603159187 | 16468995363 | `3143bcb50be130fcacbec48a6050831864314b6d9f57c45ac4c21f9d0d779dff` | 21/21 | 20/20 |
| Stage17 Patch08 | 149603421461 | 16468166347 | `1c39db29e155708dea7e5c4b8f5fb796467fdab06663a0d827924d4aebfc0bcd` | 23/23 | 22/22 |
| Stage21 Patch10 | 149604643811 | 16468870728 | `9598de18083f5b368b0321e58de10592af2b8db1393c254fc0e9c3d39d506583` | 23/23 | 22/22 |
| Stage22 Discovery11 | 149615465545 | 16468474132 | `19ce6f5a455b88f5b0aed7eb7e0eaa67b904333dcafb4e6bf0c16d1cfbba39c7` | 7/7 | 6/6 |

The Stage16, Stage17 and Stage21 artifacts embed the exact tested commit, tree, parent and branch ref. The Stage22 regression correctly took the exact-accepted-source skip path; its artifact contains `STAGE22_NATIVE_RERUN_SKIPPED_EXACT_ACCEPTED_SOURCE`. No previously accepted Stage22 Native test was rerun.

Additional automatic QA:
- Full-date differential job `149601070163`, artifact `16469710554`, SHA-256 `89fd8f4afa5a1919ee274ebec4b7883e4086bd01c3f161cd8dfe49c572ab5380`: 9/9 wide + 9/9 boundary + 18/18 legacy/actual-weave cases; 180/180 exact fields. ZIP CRC passed; downloaded digest matched the API.
- Cache-sequence job `149610045750`, artifact `16468892876`, SHA-256 `09538b46766ac6f075fc0066179d739f6827fc23e1d30c6ee0605997dae1d360`: 2/2 modes, 48/48 calls, 240/240 exact fields; 10/10 oracle self-test. ZIP CRC passed; downloaded digest matched the API.
- Canonical Names Lock run `48672120805`, run 10995, attempt 1 — `completed/success`, exact tested SHA. All eight required jobs completed successfully. Five required-job artifacts were downloaded; their SHA-256 values matched the API and all ZIP CRC checks passed.
- Eight `LEGACY diagnostic only` jobs failed, two succeeded and one was skipped. The workflow marks these diagnostics `continue-on-error: true`; they are non-gating and do not change the eight-required-job result.

The full-date and cache-sequence jobs explicitly label their results QA-only, not full Stage01 acceptance. `CANONICAL_STAGE01_FULL_ACCEPTANCE` therefore remains `NOT_ACCEPTED`.

## Acceptance boundary

Stage23 Patch11 is accepted only as the bounded immutable DROP_46 latch correction described above. Patch12 successor lookup remains unimplemented and unaccepted. Full Stage01 remains NOT_ACCEPTED. No merge to main, publication, release, or broader recurrence acceptance is implied.

Next stage in the 55-stage sequence: Stage24 Discovery12, an observation of the fixed-ID successor versus the circular successor in the captured DROP_46 order. Stage25 is Patch12; it must not be folded into this acceptance.
