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


## 2026-12-05 — Owner decision A: production-readiness candidate (not acceptance)

The owner authorizes qualifying Stage45 for the production lifecycle. The historical research PASS at dfd98e871c5aaf3fad42b24ba0ba8077790f721b, run 47495427847 / job 145600325702 / artifact 15922253428 (ZIP SHA256 e21ab454cafc8ab9bee9356beee557468b245cd0c98685452e47477c75277ac6) remains research-only. No retroactive activation or new defect is claimed.

Stage45 is evidence-only: the current production path already passes the stream matrix. No speculative source or oracle edits. Extend the existing three-path candidate, retaining all 6,787 original assertions and the exact Stage44 predecessor gate. At each of the 960 original endpoints, test the existing production rank kernels Get-Patch13AcceptedRank and Get-Patch14WideAcceptedRank using the actual stream. Compute expectations from the independent normative stream and separate Euclidean-remainder/wrap arithmetic. The candidate tests the kernels, not the full rank wrapper or the complete five-field date converter.

Short families: 1, floor(M/2)+1, M-1, M; compare rank, accepted answer, rejection count, limit. Wide families: M+1, floor(M^2/2)+1, M^2-1, M^2; compare rank, accepted word, rejection count, limit, composite, space. Require 3,840 short and 3,840 wide cases and at least one rejecting and non-rejecting case per domain. No unsupported bowl IDs or uniformity claim. Additional assertions: 960*(4*4+4*6)=38,400; total 45,187, zero failures. Source/oracle contexts remain 96 each; no extra full context calculations. The 45-minute Windows PowerShell 5.1 CI bound is unchanged.

The new artifact/metadata phase is PRODUCTION_READINESS_CANDIDATE with result PASS_PRODUCTION_READINESS_CANDIDATE_NOT_ACCEPTED. Preserve CURRENT_STAGE=44, LAST_COMPLETED_STAGE=44, Stage44 seals, and NOT_ACTIVATED/NOT_CLAIMED. Require exact checkout, full predecessor regression, candidate completed job/log, archive SHA256/CRC, metadata and independent count audit. Only after adjudication design/validate the evidence-only activation and seal lifecycle with fail-closed metadata guards, without weakening any prior gate. No Stage46/main/merge/release; no duplicate dispatch. This is a new gate, not a replay of the research-only matrix.

## 2026-12-06 — Preactivation exact lifecycle guard QA

The verified offline transition proposal has SHA256 a6303ab5cda58b573889d0a6edcf0e20605caa3df317fcfb54b24c7126b08c10, derived from frozen metadata SHA256 0d2d139811849348943aa14019e5a80256dbd49a690c2ae6773b11e8457f8f05. The existing Stage45 test now classifies those two exact byte profiles, reconstructs the 27-field proposal in memory, and requires ten distinct mutations to be rejected (premature LAST, acceptance, seal, activation; frozen predecessor alteration; duplicate, extra, missing field; wrong discovery; forged artifact). The canonical job requires the separate marker STAGE45_LIFECYCLE_QA=PASS_2_POSITIVE_10_NEGATIVE in transcript and metadata. These twelve checks are outside the unchanged 45,187 numerical assertion budget. All other metadata, including any purported sealed Stage45 state, fails closed until actual pending-SHA evidence is adjudicated and the next profile is specified. This QA pass cannot activate Stage45: the live checkout is required to remain READINESS_FROZEN, and no metadata is written. Ancestor classifier integration and exact pending/sealed profiles remain a separate gate; do not apply the proposal yet.
