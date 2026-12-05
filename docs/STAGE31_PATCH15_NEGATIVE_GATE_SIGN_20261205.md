STAGE31 / PATCH15 — NEGATIVE_GATE_SIGN
Date: 2026-12-05
Branch: Object-Pascal+Português
Frozen plan: docs/CALENDAR_55_STAGES.csv, row 31
Expected evidence: LEGACY_RETAINED_AND_FULL_REGRESSION_GREEN

Status: ACCEPTED on exact verification SHA 4084d248cc695e645de165f482e2dfad2026085f.
Acceptance record: docs/STAGE31_ACCEPTANCE_20261205.md.

Engineering decision
Stage30 established that BigDivModPositive is intentionally a positive-only primitive: a negative dividend raises ERangeError, and a non-positive divisor raises EDivByZero. That gate is part of the retained legacy contract and must not be weakened.

Stage31 therefore adds a companion production unit, src/BigIntSigned.pas, exporting BigDivModSigned. It does not modify src/BigInt.pas, test/NormativeOracle.pas, or the existing BigDivModPositive implementation. This keeps the accepted Stage30 source locks and gate intact while adding an explicit signed-division API.

Measurable contract
For every integer A and every nonzero integer B, BigDivModSigned(A,B,Q,R) returns Euclidean quotient/remainder satisfying:
1. A = Q*B + R.
2. 0 <= R < abs(B).
3. B may be positive or negative.
4. A may be positive, negative, or zero (including textual -0).
5. B=0 raises EDivByZero.

The implementation uses abs(A), abs(B), the existing BigDivModPositive primitive, and a one-step quotient adjustment when A is negative and the positive division has a nonzero remainder. It must not use repeated subtraction or a loop proportional to the quotient.

Frozen deterministic corpus
- 17 signed A values: -(M+1), -M, Low(Int64)-1, Low(Int64), -2^32, -2, -1, -0, 0, 1, 2, 2^32-1, 2^32, High(Int64), High(Int64)+1, M, M+1.
- 8 signed divisors: -M, -7, -2, -1, 1, 2, 7, M.
- 136 signed-division rows.
- Three zero-divisor controls for A=-1, 0, and 1; all must report EDivByZero.
- Every successful row is independently checked for exact quotient and remainder by Python arbitrary-precision integers, using r = A % abs(B) and q = (A-r) // B. The oracle also checks the identity and remainder range.

Legacy-retention regression
The Stage31 Native runner first executes the accepted Stage30 discovery runner on the exact Stage31 SHA:
- All 568 Stage30 rows must still match.
- BigDivModPositive(-1,1) must still raise ERangeError in the expected-red subprocess.
- Non-positive divisor gates must still raise EDivByZero.
- BigInt.pas and NormativeOracle.pas must match their frozen source locks.
The runner also verifies that these frozen legacy files did not change between the Stage31 parent and Stage31 HEAD.

Acceptance gates
1. 136/136 signed division rows match the independent Python oracle.
2. 3/3 zero-divisor controls report EDivByZero.
3. All quotient/remainder identities and Euclidean remainder bounds pass.
4. Stage30 legacy-retention regression passes on the same exact SHA.
5. FPC 3.2.2 compile and Native execution pass.
6. Evidence manifest hashes and ZIP CRC validate; exact SHA, tree, and parent are recorded.
7. Stage01 Native and any source-triggered prior workflows complete successfully on the exact patch SHA.

No merge, main change, release, or publication is included in this stage.

## Final acceptance result

Stage31 Native run 47523858507/job 145685867530 succeeded on the exact SHA. The 139-row signed-division oracle and the 568-row Stage30 legacy-retention regression both matched with zero mismatches. Artifact 15934665894 was independently downloaded and audited: outer SHA-256 d8afaf8b46842397c8a3bccf59ab472dcaee09d3d12166b8643f28d4ea3cee44; outer CRC 30/30; Stage30 and Stage31 inner bundles and manifests passed. Same-SHA prior workflow regressions completed successfully; Stage11 and Stage13 retain their own independent acceptance-review note.

NEXT: Stage32/DISCOVERY16_YEAR_LIMIT_5778, frozen plan row 32. No merge, main change, release, or publication.
