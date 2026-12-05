# Stage30 — DISCOVERY15_NEGATIVE_GATE_SIGN

Date: 2026-12-05  
Branch: `Object-Pascal+Português`

## Discovery question

Does the live signed-`TBigInt` path preserve the sign consistently, and do positive-only gates reject negative operands with the documented exception class?

The branch-specific review found no pre-existing Stage30 contract or legacy function named `calendar_date_spaghetti`; that material belongs to a different branch and is not used here. This discovery is grounded only in the current Object-Pascal source.

## Live path

`src/BigInt.pas`:
- `BigCompare`: signed ordering.
- `BigRegularModPositive`: Euclidean remainder for signed dividend and positive divisor.
- `BigDivModPositive`: positive-only division; negative dividend raises `ERangeError`, non-positive divisor raises `EDivByZero`.
- `BigToUInt32Exact`: negative or out-of-range value raises `ERangeError`.
- `BigToInt64Exact`: exact signed 64-bit conversion with explicit `Low(Int64)` boundary.

No production source is changed in this discovery.

## Measurable contract

Input corpus:
- 17 signed values spanning `-(M+1)`, `-M`, `Low(Int64)-1`, `Low(Int64)`, `-2^32`, negative small values, `-0`, zero, positive small values, `2^32-1`, `2^32`, `High(Int64)`, `High(Int64)+1`, `M`, and `M+1`.
- Positive divisors `1, 2, 7, M`.
- Multipliers `-2, -1, +1, +2`.
- Invalid decimal sign strings `""`, `"-"`, `"--1"`, `"+1"`.

Expected outputs:
- 17 sign/decimal normalization rows.
- 289 pairwise comparison rows.
- 68 Euclidean modulo rows.
- 68 positive-division rows; negative dividends must yield `ERangeError`.
- 2 non-positive-divisor gate rows; both must yield `EDivByZero`.
- 17 `UInt32` conversion rows.
- 17 `Int64` conversion rows.
- 68 signed multiplication rows.
- 1 `BigFromInt64(Low(Int64))` equivalence row.
- 4 invalid-decimal parse rows; all must yield `EConvertError`.

Independent oracle: Python's arbitrary-precision signed integers, Euclidean `%`, `divmod` for nonnegative dividends, and explicit 32-/64-bit bounds. It does not call or port the Pascal implementation.

## Expected RED and gate

The isolated expected-red control invokes the live `BigDivModPositive(-1, 1)` path without catching the exception. It must exit nonzero and log `ERangeError`. The normal probe separately catches and records that exception as an expected gate result. This is a deliberate negative control, not an assertion that the production implementation is defective.

## Acceptance

Accept Stage30 only if:
1. All 568 deterministic output rows exactly match the independent Python oracle, with zero mismatches and no duplicate/missing rows.
2. The negative-gate subprocess exits nonzero and its log contains `ERangeError`.
3. The non-positive divisor controls report `EDivByZero`; negative modulo results are normalized into `[0,D-1]`.
4. The live `BigInt.pas` and `NormativeOracle.pas` blobs match their frozen source locks; no production code changes occur.
5. The evidence bundle has a complete SHA-256 manifest and passes ZIP CRC validation.

## Final acceptance result

Stage30 was accepted on exact verification SHA 843c80187b2587124e8e2c1c3c4e5f1d7734ef7f.
- Native run 47523193081, job 145683834812: SUCCESS.
- Artifact 15933604212, outer SHA-256 0b7e2086cbdce3bd3c7c215a04fb6617a75a1ded9c50185391e1fe9f1103ac4e.
- 568/568 rows; zero mismatches; actual and expected TSV files byte-identical.
- Negative-gate control exit 217 with ERangeError.
- BigInt.pas and NormativeOracle.pas source locks passed.
- Outer ZIP CRC 16/16; inner bundle SHA-256 8745bbbf28538dec6056103c8ca728c93397a1d9048eb773f6e14adc127a8fec, CRC 13/13; manifest 12/12.
- Stage01 regression run 47523193130/job 145683835090 and Canonical Names Lock run 47523193084/job 145683835013 both succeeded on the same SHA.

The initial failed attempts were harness defects only: shallow checkout omitted HEAD^; FPC path flags were separated from their arguments; the probe emitted a partial OK prefix before conversion exceptions. Each was corrected, and the final exact-SHA run passed. No production BigInt or NormativeOracle source changed in Stage30.

NEXT: Stage31/PATCH15_NEGATIVE_GATE_SIGN is authorized by frozen plan row 31. The patch adds a separate signed Euclidean division unit while retaining BigDivModPositive and its negative-input ERangeError gate. See docs/STAGE31_PATCH15_NEGATIVE_GATE_SIGN_20261205.md. No merge, main change, or publication.


Workflow dispatch note: this discovery is invoked through the branch's reusable Stage30 job; the one-time trigger commit is explicitly tagged `[stage30]` so accepted Stage29 Native is not rerun.

## Final acceptance result

Stage30 was accepted on exact verification SHA 843c80187b2587124e8e2c1c3c4e5f1d7734ef7f.
- Native run 47523193081, job 145683834812: SUCCESS.
- Artifact 15933604212, outer SHA-256 0b7e2086cbdce3bd3c7c215a04fb6617a75a1ded9c50185391e1fe9f1103ac4e.
- 568/568 rows; zero mismatches; actual and expected TSV files byte-identical.
- Negative-gate subprocess exit 217 with ERangeError.
- BigInt.pas and NormativeOracle.pas source locks passed.
- Outer ZIP CRC 16/16; inner bundle SHA-256 8745bbbf28538dec6056103c8ca728c93397a1d9048eb773f6e14adc127a8fec, CRC 13/13; manifest 12/12.
- Stage01 regression run 47523193130/job 145683835090 and Canonical Names Lock run 47523193084/job 145683835013 both succeeded on the same SHA.

The initial failed attempts were harness defects only: shallow checkout omitted HEAD^; FPC path flags were separated from their arguments; the probe emitted a partial OK prefix before conversion exceptions. Each was corrected, and the final exact-SHA run passed. No production BigInt or NormativeOracle source changed in Stage30.

NEXT: Stage31/PATCH15_NEGATIVE_GATE_SIGN is authorized by frozen plan row 31. The patch adds a separate signed Euclidean division unit while retaining BigDivModPositive and its negative-input ERangeError gate. See docs/STAGE31_PATCH15_NEGATIVE_GATE_SIGN_20261205.md. No merge, main change, or publication.
