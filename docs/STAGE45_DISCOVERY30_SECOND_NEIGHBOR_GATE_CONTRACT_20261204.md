# Stage45 — Discovery30: second-neighbor interaction around moving Year-5000 gates

Date: 2026-12-04
Status: research-only contract; no activation, production patch, or stage acceptance.

## Purpose

Stage44 (Discovery29) checked target dates at offsets -1, 0, +1 around four moving Year-5000 gate boundaries. Stage45 extends that exact boundary question to the second-neighbor offsets -3, -2, +2, +3. The purpose is to detect a one-to-several-day displacement or interaction that is not visible in the immediate-neighbor sample.

The implementation under test remains unchanged. The oracle is the independent normative path in oracle/NormativeScroll.ps1; no implementation output is used to construct expected values.

## Frozen predecessor

The required sealed predecessor is commit 700d20392f97757c97dd7a92a3e343263bd12c4b. Its exact-SHA sealed-regression run is 47411880079, job 145326028916, artifact 15884006241. The artifact ZIP SHA-256 is 71ce1cddaeb7e54df8f69014ed6c6422d6d3ec0290caa7a4531dc47a1916985f and its ZIP CRC check passed. The artifact reports three prior phases and 60/60 prior-phase evidence items; the Stage44 sealed-regression transcript reports 5,027 assertions passed and zero failed. The regression status is PASS_NOT_ACCEPTED: the regression passed, while no new Stage44 candidate acceptance was claimed. The Stage45 job is a downstream job in canonical-names-lock.yml and requires the same-run stage44-candidate-execution reusable workflow to finish successfully on the exact same SHA. The research artifact records the canonical run ID and this dependency result.

The test requires commit 700d20392f97757c97dd7a92a3e343263bd12c4b to be an ancestor of the checkout and DEVELOPMENT_STAGE.md to still report CURRENT_STAGE=44, LAST_COMPLETED_STAGE=44, STAGE44_NATIVE_ACCEPTANCE=IMPLEMENTING_SHA_ACCEPTED, and STAGE44_SEAL_COMMIT_NATIVE_RECHECK=PASS. The accepted Stage44 seal SHA is 5b6ac99b5746492f1ff58f155e063df8ac897c8e.

Stage45 must not modify DEVELOPMENT_STAGE.md or any src/ or oracle/ file. The research result is recorded only in a Stage45 evidence artifact.

## Measurable contract

Let F be Get-NormFoundationDay. Let Y be Get-NormYear5000(F), with O=Y.OpenGateDay and C=Y.CloseGateDay. The six calculation days are:

- O-1, O, O+1
- C-1, C, C+1

For each calculation day d, independently compute:
- current = Get-NormYear5000(d)
- previous = Get-NormPreviousYear(d, KnownYear=current)
- next = Get-NormNextYear(d, KnownYear=current)

The four ordered gates are:
1. previous.OpenGateDay
2. previous.CloseGateDay
3. current.CloseGateDay
4. next.CloseGateDay

For each gate g, target offsets are exactly [-3, -2, +2, +3]. This gives 16 unique target days per calculation day, 96 source contexts, and 96 independent oracle contexts.

For each target day:
- actual context: Invoke-CalendarDateSpaghetti(calculationDay=d, targetDay=t)
- expected context: Invoke-NormSauce(d,t)
- for seals 1..10, compare First and Step, enforce First in [1,M], Step in {-1,+1}, legacyOrderMemoryWriteCount=58, and patch12InvocationCount=1.

The endpoint matrix is 6 calculation days × 4 gates × 4 offsets × 10 seals = 960 endpoints. Each endpoint has six assertions.

## Mixed interaction oracle

For each of the four adjacent calculation-day pairs (0,1), (1,2), (3,4), (4,5), each of four gate indices, each adjacent pair in the ordered offset list [-3,-2,+2,+3], and each seal 1..10, compute the mixed First finite difference modulo M and the Step-sign parity. Compare actual and normative results.

This produces 4 × 4 × 3 × 10 = 480 rectangles, with two assertions per rectangle.

## Exact assertion budget

- Structural guards: 67 (one six-day uniqueness guard and 11 guards for each calculation day).
- Endpoint assertions: 960 × 6 = 5,760.
- Mixed-rectangle assertions: 480 × 2 = 960.
- Total: 6,787 assertions; expected failures: zero.

The test also enforces exact source/oracle context, endpoint, rectangle, grid, and guard counts. All day arithmetic and gate offsets use System.Numerics.BigInteger.

## Execution and evidence requirements

- Windows PowerShell 5.1 on Windows.
- Exact checked-out HEAD equals the workflow SHA; clean checkout before evidence generation.
- The Stage44 sealed predecessor is an ancestor and its lifecycle metadata matches the values above.
- The only changes since the Stage44 sealed predecessor are this research contract, its test, and the Stage45 job added to canonical-names-lock.yml.
- Run the test once on the new exact SHA, only after the same-run Stage44 sealed-regression reusable workflow succeeds; no duplicate dispatch or rerun absent new evidence.
- Preserve transcript and metadata containing project ID, exact SHA, predecessor/recheck identity, runtime, all matrix counts, assertion counts, and explicit NOT_ACTIVATED / NOT_CLAIMED markers.
- Verify the completed run, job, log, exact SHA, artifact identity, artifact SHA-256, and ZIP CRC before adjudicating the research result.

## Interpretation

A complete exact-SHA run with 6,787/6,787 assertions, all matrix counts exact, and zero failures establishes Stage45 research PASS only. It does not activate Stage45, alter LAST_COMPLETED_STAGE, accept a production change, or authorize main, merge, or release.

If a mismatch appears, preserve the first failing tuple (calculation-day index, gate index, offset, seal), compare actual and independent normative values, and isolate the cause. Do not label a mismatch EXPECTED_RED or change production code without a demonstrated defect and the applicable project gate.
