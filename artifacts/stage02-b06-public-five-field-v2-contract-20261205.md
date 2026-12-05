# B06 public five-field Native differential — candidate V2 contract

Date: 2026-12-05  
Project: PC-BRANCH-WAT-SPANISH  
Branch: WAT+Español  
Candidate base HEAD: d0ccd1cd18b72cb2289193b8b1e62c76f0f7b5f9  
Candidate: OPTION_B_B06_PUBLIC_FIVE_FIELD_V2  
Status at contract commit: PENDING_NATIVE; QA_ONLY_CANDIDATE_NOT_ACCEPTED

## Correction to the B10 evidence summary

B10's statement that the full repaired B06 Native run had not executed is stale. Run 47361555968, job 145140152797, completed successfully on HEAD 7abdb52e78bca9c8b245229d829159ea1b3a7f11. Its artifact 15855767846 was downloaded and independently checked during this resume:

- Artifact ZIP SHA-256: 377d57e94b0a8b5752ad61eddd54f65e931454b35b0af96415e0f0efe1983f12.
- ZIP integrity: all entries passed CRC.
- Four boundary records matched all five public fields.
- Full independent weave comparison: 72,724 bytes.
- The year-5001 target -15053458 was included and matched [5001, 9, 1, 41, 1].
- Native elapsed time 15.995322 seconds; sampled peak RSS 284,622,848 bytes.

This is valid earlier QA-only evidence, but it was produced on an earlier HEAD and did not identify the historical closing+1 case as a separately named fresh-instance witness. The V2 run is additive evidence on a candidate derived from the current verified HEAD. Neither run auto-accepts Stage02.

## Measurable contract

### Inputs and source locks

The candidate is generated from the current branch HEAD recorded above. The immutable source pins are recorded in candidates/option-b/b06_public_five_field_v2.json and rechecked against Git blobs by the runner and workflow.

The normative calendar WAT, bootstrap, wide-integer implementation, Option B residue primitive, boundary oracle, independent weave oracle, and existing QA adapters are not modified.

### Temporary candidate layout

A fresh instrumented WAT copy is generated and compiled for this run only. Three QA buffer globals are relocated:

| Symbol | Original | QA-only address |
|---|---:|---:|
| s_WF_OUT | 213000 | 49000000 |
| s_CT_SLOTS_A | 1000000 | 49040000 |
| s_CT_SLOTS_B | 1020000 | 49064000 |

Each buffer is sized for 5,778 i32 elements (23,112 bytes) and has 64-byte sentinel guards before and after it. The trace reservation is separately bounded. The full relocation is deliberately QA-only; it is not a production memory-layout change.

### Independent oracle

Expected values are computed without reading WAT or WASM output:

1. The branch's independent calendar boundary oracle derives the directional seals, gates, year structure, cutlet partition and names, month lengths and names, and expected public fields.
2. The independent combinatorial weave oracle counts and fully unranks each month word.
3. Endpoint fields are reconstructed from the complete independent word and gate offsets and cross-checked against the calendar oracle.
4. The Native run compares the five public accessors and complete structure/weave against these expected records.

### Native cases

The Native runner creates a fresh WebAssembly instance for every case:

1. previous-close — year 4999.
2. current-open+1 — year 5000.
3. current-close — year 5000.
4. next-open+1 — year 5001.
5. historical-closing+1-year5001 — explicit fresh-instance retest of the original public-API OOB witness.

The fourth and fifth records intentionally refer to the same civil day. The independently derived year-5000 close equals the year-5001 open; therefore closing+1 and next-open+1 both resolve to -15053458. The fifth record is an explicit repeat under a separate fresh Native instance, not a claim that a fifth distinct date exists.

The historical witness is tied to run 46741817438, artifact 15538077087, and the old WASM SHA-256 09df98e5da566bd1b9b42c73a9b11c425c681ec02f4d44f996d7abccc4b84be5. The original observation was a real public-API out-of-bounds trap, not an expected-red.

### Bounds and required evidence

- Independent oracle: address-space limit 768 MiB, CPU limit 90 seconds, wall watchdog 120 seconds.
- WAT compile timeout 60 seconds; validation timeout 30 seconds.
- Native timeout 180 seconds; sampled RSS limit 1 GiB; Node heap limit 256 MiB.
- Required: exact branch/HEAD/source pins, fresh candidate WAT and WASM SHA-256, all five public fields for all five records, complete weave and structure comparisons, guard integrity, trace records including the year-5001 index-5000 crossing, exit code, elapsed time, sampled RSS, and a SHA256SUMS manifest.

## Acceptance boundary

A PASS here means only that this fresh QA-only B06 candidate passed the specified Native differential. It does not accept Stage02, open Stage03, change production integration, or authorize main/merge/release. Stage02 remains open until its other independent gates and whole-stage adjudication are satisfied.


## Execution-history addendum

The first V2 workflow attempt, run 47507786691 / job 145635919680, stopped during the runner preflight before compiling or executing the B06 Native cases. The Python syntax-check step had created untracked tests/__pycache__ files, and the runner correctly refused to proceed with an unexpectedly dirty checkout. This was a harness hygiene failure, not a calendar, oracle, WASM, or Native result. Its minimal artifact is 15926964914 (ZIP SHA-256 31d538a9b0ef85b805c444f0a3ae7fd9d76f036d34a66c2749d8286e0ae6736a).

The workflow now directs Python bytecode cache output to /tmp/b06-v2-pycache. The runner also checks that the candidate base HEAD is an ancestor of the tested commit, so this narrowly scoped workflow fix does not require rewriting branch history. The next run is the first V2 Native execution; no B06 Native case was executed in attempt 47507786691.
