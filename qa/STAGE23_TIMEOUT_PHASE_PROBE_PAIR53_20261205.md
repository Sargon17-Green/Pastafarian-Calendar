# Stage23 timeout phase probe — original pair 53 — 2026-12-05

## Identity and exact baseline

- Project: `PC-BRANCH-FALSE-ARABIC`; branch `FALSE+العربية`.
- Diagnostic run: [47530473685](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47530473685), job [145706275098](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47530473685/job/145706275098), workflow HEAD `90ab026c2170f11948a4005a16713fc28a717b37`.
- Artifact [15936449812](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47530473685/artifacts/15936449812), 294,383 bytes, 65 ZIP members, CRC 65/65, SHA-256 `e110745d3d086d3be080bc895b1c8a9274b067b29b30bde6d9d63a00569b1df2`.
- Frozen source lock `422874de123623dc262eecc80e3624fc9f02c281`; runtime source `eb3135565a8670cced3f6bbca4dbf7b014c45634`; runtime binary SHA-256 `a514687e12a8b400a678319b019edd59d98aa82ec3f41303ed67c3f2e78e2c0f`.
- Target: original mode, corpus pair index 53, exact ordered pair `[-1258434623995465034, -4785916979835357875]`.
- Crucial baseline check: the generated uninstrumented program hash was exactly the timed-out cell's program hash `65ba067602bf4dce23f4fc0d35b8cc2ae96d28019e73aab25697980c688e7c9c`. Marker-only edits were removed by reverse-diff and reconstructed the base fixture byte-for-byte. No production source/runtime was modified.

## Result

<badge color="warning">DIAGNOSTIC ONLY — NOT NATIVE PASS</badge>

- The process emitted the full-path success marker and the cleanup-begin marker at **514.729911 s**, while the process was still alive.
- The measured heap count at that point was **81,388,361 cells**.
- The cleanup-end marker was not observed. The process hit the unchanged 600-second watchdog and returned **exit 124** at **600.039729 s**.
- Time from full-path output to watchdog: **85.309818 s**. Stdout was 101 bytes; stderr was empty.
- 599 process samples were captured. Peak sampled RSS was **1,907,676 KiB**; peak sampled virtual size was **1,911,904 KiB**. The final sample still showed the process running, with RSS down to 491,144 KiB, consistent with ongoing cleanup rather than an OOM kill.
- Receipt fields: `diagnostic_only=true`, `diagnostic_pass=false`, `stage_acceptance=false`, `production_source_modified=false`, `production_promotion=false`.

## Cross-check against the cleanup-only diagnostic

The separate state-equivalent cleanup probe measured 81,582,728 drops in 111.988098 s. Its observed rate is approximately 728,495 drops/s. Applying that rate to pair 53's 81,388,361 cells gives an **estimate** of 111.72 s for cleanup and 626.45 s total (about 26.45 s beyond the 600 s cap). This is a cross-run estimate, not a measured pair-53 cleanup duration; pair 53 itself did not emit the cleanup-end marker.

## Adjudication

- For original pair 53, the numerical full-path output was reached before the watchdog; the timeout occurred during the cleanup phase.
- This is not a Native PASS: the process did not finish cleanup or exit 0. The cell remains NOT_ACCEPTED.
- The result supports cleanup as a material contributor to the 26-cell timeout cluster, but it does not establish the exact phase for each of the other 25 cells.
- Keep the 600 s / 2 GiB gates unchanged. Do not rerun the 26 cells blindly and do not weaken the acceptance contract.
- Next: run the corresponding marker-only phase probe for one failed instrumented cell (pair index 8), using its exact prior program hash, then compare whether the same cleanup bottleneck affects both modes. No Stage24, main, merge, release, or production changes.
