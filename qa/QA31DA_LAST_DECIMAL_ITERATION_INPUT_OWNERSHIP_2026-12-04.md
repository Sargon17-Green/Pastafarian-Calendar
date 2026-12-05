# QA31DA — last-decimal-iteration input ownership and entry-state proof

**Project:** `PC-BRANCH-BEFUNGE98-KYRGYZ`  
**Branch:** `qa-befunge98-stage1-order-isolation-20261008`  
**Review base:** `e653700673cc96b2b6efaedc4d6862f5927db6d0`  
**Active source:** `src/work_counts.b98`, Git blob `7418e1ec5fe88fe5c14b75710dea2d5607527f28`, SHA-256 `a59c1066843abfde9b059e9ec62b2c9daf0483f116095bbd78c19cf28ab59137`  
**Execution source/head in QA31CZ traces:** source commit `4644e9a42b091fec7ab05d0c4d9b5ff4c256b909`, execution head `4526a6bfbe79b0800b5a3994fd96efe52094c59c`; the active source blob is identical at the current QA branch head.

## Result and scope

The nine cells first read by the QA31CZ final suffix are now connected to the last decimal iteration's state for every **valid input that performs at least one decimal iteration**, by composition of the already-established source contracts:

- QA31CK: `VALID` ownership and the first validation gate.
- QA31CL: shared decimal-loop rank/termination.
- QA31CM: source-derived digit-kernel recurrence and output equations.
- QA31CP: active signed-increment gate replacement and its `z<0`, `z=0`, `z>0` cases.
- QA31CU: pinned source/patch composition.
- QA31CZ: four physical traces, independent references, and exact suffix read-before-write ownership.

The new checker `qa/qa31cz_last_iteration_inputs.py` was run offline against the exact QA31CZ trace artifact. It verified all 77 SHA256 manifest entries, ZIP CRC, the four trace streams, 160,220 physical steps, all nine last-writer/read events, and the six final-iteration writes. It also checked 43,680 exact-integer algebra cases (including magnitudes above `M`); these are regression sanity checks, not the all-input proof. It does not install or execute PyFunge and does not dispatch a Native run.

This is an **entry-state/last-writer proof**, not a complete proof that every arbitrary input follows the same suffix route, not a global architecture/geometry audit, and not Stage1 acceptance. `CURRENT_STAGE=1`, `LAST_COMPLETED_STAGE=0`, `FULL_FUNCTIONAL_QA_PASS=NO`, and `GEOMETRIC_SPAGHETTI_QA_PASS=NO` remain unchanged.

## General valid nonzero input

Let the two sign bits be \(s_C,s_T\in\{0,1\}\), magnitudes be arbitrary nonnegative integers \(m_C,m_T\), and define

\[
\alpha=1-2s_C,\qquad \beta=1-2s_T,\qquad M=2^{127}-1.
\]

A valid input additionally excludes negative zero: \(s_C=1\Rightarrow m_C>0\) and \(s_T=1\Rightarrow m_T>0\). For a valid input that performs an iteration, \(q=\max(m_C,m_T)>0\). Let \(n\) be the decimal digit count of \(q\), \(P=10^{n-1}\), and split each magnitude at the most-significant decimal place:

\[
m_C=P B+L_C,\quad m_T=P D+L_T,\quad 0\le L_C,L_T<P.
\]

Since \(P\) is the highest place of the larger magnitude, \(B,D\in\{0,\ldots,9\}\) and they are not both zero. The last-iteration entry values are therefore:

\[
\begin{aligned}
VALID&=1, & B&=\lfloor m_C/P\rfloor, & D&=\lfloor m_T/P\rfloor, & P&=10^{n-1},\\
INC&=P(\alpha B+\beta D), & DIFF&=P(\alpha B-\beta D),\\
GAP&=\alpha L_C-\beta L_T,\\
U&=(\alpha L_C+\beta L_T)\bmod M, &
V&=(\alpha L_C-\beta L_T)\bmod M.
\end{aligned}
\]

These are exactly the roles of the nine suffix-read cells: `VALID`, `B`, `D`, `P`, `INC`, `DIFF`, `GAP`, `U`, and `V`. `GAP/U/V` contain the lower `n-1` digit contributions; `INC/DIFF` are the current most-significant digit contributions. The QA31CM recurrence supplies the per-digit updates; QA31CL supplies the termination/rank fact; QA31CP/QA31CU carry the recurrence through the active signed-gate replacement.

The final iteration then gives

\[
B'=\lfloor B/10\rfloor=0,\quad D'=\lfloor D/10\rfloor=0,\quad P'=10P,
\]

and the accumulator identities are exact:

\[
\begin{aligned}
GAP+DIFF &= \alpha m_C-\beta m_T,\\
(U+INC)\bmod M &= (\alpha m_C+\beta m_T)\bmod M,\\
(V+DIFF)\bmod M &= (\alpha m_C-\beta m_T)\bmod M.
\end{aligned}
\]

No input-magnitude ceiling is introduced; only `U` and `V` are residues modulo \(M\). The signed-increment patch is needed for the `INC`/sum arm, while the QA31CP contract keeps the difference and the `GAP/U/V` recurrence consistent for negative, zero, and positive signed increments.

## Physical writer/read evidence

QA31CZ run `47394513618`, job `145256350042`, completed/success. Artifact `15872282615` has digest `sha256:8897479c647ff4e967ec09b62db41fd9487e6fc6f5dcad6c695e9069bb7b3661`; its ZIP CRC passed and its 77-entry SHA256 manifest was independently rechecked. The archive contains four candidates and eight successful independent reference receipts. The exact first suffix read order is `GAP, DIFF, U, INC, V, P, B, D, VALID` in all four traces.

| Cell | Address | Last writer IP (`p`) | First suffix reader IP (`g`) | First suffix writer IP (`p`) |
|---|---:|---:|---:|---:|
| `VALID` | `(19,1696)` | `(1332,480)` | `(677,765)` | — |
| `B` | `(23,1697)` | `(765,1518)` | `(1337,670)` | `(765,1518)` |
| `D` | `(29,1698)` | `(399,195)` | `(664,1050)` | `(399,195)` |
| `P` | `(31,1699)` | `(100,1512)` | `(1038,100)` | `(100,1512)` |
| `INC` | `(43,1702)` | `(962,480)` | `(174,195)` | — |
| `DIFF` | `(47,1703)` | `(1041,860)` | `(1433,1620)` | — |
| `GAP` | `(59,1705)` | `(575,959)` | `(860,80)` | `(575,959)` |
| `U` | `(61,1706)` | `(1440,575)` | `(193,195)` | `(1440,575)` |
| `V` | `(67,1707)` | `(1145,204)` | `(385,753)` | `(1145,204)` |

The first suffix write, where present, occurs strictly after that cell's first suffix read. `VALID`, `INC`, and `DIFF` are not overwritten in the suffix. The other six first suffix writes are the final iteration's `B/D/P` quotient/place update and `GAP/U/V` accumulator update.

For the two trace inputs `0 909909 0 808808` and `1 909909 1 808808`, \(n=6\), \(P=100000\), \(B=9\), and \(D=8\):

| Cell at suffix entry | Positive pair | Negative pair | Value after the suffix's first write, positive / negative |
|---|---:|---:|---:|
| `VALID` | `1` | `1` | unchanged |
| `B` | `9` | `9` | `0 / 0` |
| `D` | `8` | `8` | `0 / 0` |
| `P` | `100000` | `100000` | `1000000 / 1000000` |
| `INC` | `1700000` | `-1700000` | unchanged |
| `DIFF` | `100000` | `-100000` | unchanged |
| `GAP` | `1101` | `-1101` | `101101 / -101101` |
| `U` | `18717` | `M-18717` | `1718717 / M-1718717` |
| `V` | `1101` | `M-1101` | `101101 / M-101101` |

The healthy and forced-mask-33 traces have identical values in all nine cells for each sign pair. The intervention changes the stack accumulator/branch result, not these nine last-iteration inputs. The checker verifies the exact last-writer tick, IP, value, first suffix read, and first suffix write for every cell in every trace. The following tick triples are for the healthy positive / healthy negative traces respectively (writer, first suffix read, first suffix write; `—` means no suffix write):

| Cell | Positive ticks | Negative ticks |
|---|---:|---:|
| `VALID` | `18923, 39842, —` | `18847, 39758, —` |
| `B` | `31302, 33644, 33687` | `31220, 33560, 33603` |
| `D` | `31386, 33726, 33771` | `31304, 33642, 33687` |
| `P` | `31202, 33540, 33587` | `31120, 33456, 33503` |
| `INC` | `32030, 32603, —` | `31948, 32519, —` |
| `DIFF` | `32216, 32497, —` | `32134, 32413, —` |
| `GAP` | `30156, 32432, 32541` | `30074, 32348, 32457` |
| `U` | `30626, 32584, 33011` | `30544, 32500, 32927` |
| `V` | `31116, 33056, 33501` | `31034, 32972, 33417` |

## Separate paths: zero iterations and invalid input

- **Valid zero iteration:** \(m_C=m_T=0\), so \(q=0\) and there is no `n` or final decimal iteration. This path is explicitly excluded from the last-iteration formula. It is separately covered by the QA31CP `0 0 0 0` zero-loop Native control and the QA31CT both-zero valid Native case.
- **Invalid input:** `VALID=0`; it does not enter the valid arithmetic loop. It is separately covered by the QA31CK 36-class validity owner, QA31CT's six semantic-invalid Native cases (including both negative-zero cases and out-of-domain signs), and QA31CR's nine raw-negative lexical probes.

QA31CP run `45635056768` / job `139278155210` completed/success; artifact `15030924408`, digest `8e3a1572686e5fd9dcbd2f7717c9590bcdd119be6c0053745e6df4b7fe157696`. Its log reports four original/candidate pairs, two forced numeric divergences, and nine negative controls. QA31CT run `45699183636` / job `139504468512` completed/success; artifact `15062438663`, digest `9bfb863c51e2eab6efac64a39fbf82eb84ce535a2c97583eb52ebbc0d2eb6a2b`. Its log reports six invalid, eight valid, two above-modulus-valid cases, and 38 Native invocations. Stage1 regression run `45699183338` is completed/success with 30/30 jobs successful; that is regression evidence, not Stage1 acceptance.

## Explicit non-claims and next

- No Native replay was performed; the trace ZIP's `pyfunge-0.5rc2.tar.gz` member is a zero-byte bind-mount placeholder. The separate runtime artifact/run was verified by its CI log and digest, but not downloaded or executed here.
- No production source was changed. No main/merge, Stage2, or release action was taken.
- Stage1 remains **NOT_ACCEPTED**. This result closes only the requested last-writer/last-iteration entry-state proof.
- Next bounded work: continue the QA31CX-listed active-architecture semantic-owner/geometry audit, tracing actual data/control writes and genuine computational routes. Do not repeat QA31CZ, QA31CP, or QA31CT Native runs; do not infer global ownership or Stage1 acceptance from this result.

## Reproduction

```bash
python3 qa/qa31cz_last_iteration_inputs.py /path/to/QA31CZ_47394513618.zip \
  --output qa/evidence/qa31cz/last_iteration_inputs.json \
  --source src/work_counts.b98
```

`--source` is optional; when supplied, the checker verifies both the Git blob SHA and SHA-256 of the active source. The script writes a JSON result containing the four trace-level audits and generic invariant formulas. This script is an offline evidence auditor, not a Native runner.

## Artifact checksums

- `qa31cz_last_iteration_inputs.py` SHA-256: `93b6e81b791a0109101cff42eebf7ab2055a21ae4a1f19be41ca5ca434c21dfc`
- `last_iteration_inputs.json` SHA-256: `fc39b7888816d931012c2fc1ed151fa9abed6cb760921cd659e98ac508beb0cb`