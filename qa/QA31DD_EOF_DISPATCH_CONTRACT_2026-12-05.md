# QA31DD — EOF dispatch into row32: source decode and Native trace

Date: 2026-12-05  
Project: PC-BRANCH-BEFUNGE98-KYRGYZ  
Branch: qa-befunge98-stage1-order-isolation-20261008  
Boundary: existing Stage 1 QA only. No production-source or reference mutation, no Stage 2, merge, main, tag, release, or publication.

## Pinned inputs

- Active source: src/work_counts.b98; Git blob 7418e1ec5fe88fe5c14b75710dea2d5607527f28; SHA-256 a59c1066843abfde9b059e9ec62b2c9daf0483f116095bbd78c19cf28ab59137.
- Independent count reference: reference/work_counts.b98; Git blob f941efc793c9eee4accf5d03873f8ed029b16725.
- Independent save reference: reference/save.b98; Git blob 7b5e79aa6e2bfb636717cb018a3db6a13fb2bb44.
- PyFunge 0.5-rc2 source archive SHA-256 e72d8beec82082134a752c9e23f131092bf1fe9e0f39d2c20c9de25bfbcfd4ac.

## Reconciliation of accepted evidence

### QA31CT

- Run 45699183636; job 139504468512; artifact 15062438663.
- Downloaded artifact ZIP SHA-256: 9bfb863c51e2eab6efac64a39fbf82eb84ce535a2c97583eb52ebbc0d2eb6a2b; CRC passed.
- Receipt: six invalid-semantic and eight valid-semantic cases; 38 Native invocations.
- All 14 raw inputs end in LF. The artifact contains native.log and qa31ct_semantic_domain.json, but no trace/step member.
- Therefore QA31CT establishes output semantics for its tested domain, not physical row32 coverage.

### QA31CZ

- Run 47394513618; job 145256350042; artifact 15872282615.
- Downloaded trace ZIP SHA-256: 8897479c647ff4e967ec09b62db41fd9487e6fc6f5dcad6c695e9069bb7b3661; 78 members, CRC passed, 77-member SHA-256 manifest verified.
- Four physical traces, 160,220 steps total, eight independent Native reference invocations.
- In each trace row29 read mem[3,49]=0, its j offset was zero, and row32/row35 were absent. The row26 p at (344,26) wrote zero to mem[3,49] before that read. The four 18-byte input files end in LF.
- QA31CZ therefore establishes the direct-fill path, not the EOF-pending-token path.

### QA31CS

The raw-grammar matrix already includes a four-field bare-EOF positive control and malformed three-field/fifth-field cases, but its result is output-only and contains no site trace. It does not include the two-field EOF prefix selected below.

## Static source decode

The independent decoder evaluates only the pinned active source and the relevant straight-line instruction rows:

1. row6 x at (73,6) transfers to (10,29).
2. row29 reads mem[3,49]. Its j offset is 61 times that flag:
   - flag 0: x at (150,29) transfers to row38 at (10,38);
   - flag 1: x at (211,29) transfers to row32 at (10,32).
3. row14 writes mem[3,49]=1 when a token is pending. row26 commits the token and writes mem[3,49]=0.
4. Only after entering row32 does the program read mem[1,49] and test mem[1,49] > 3.
   - values 0 through 3 transfer to row35;
   - values greater than 3 transfer to row44.
5. row35 appends mem[2,49] to cell (10+mem[1,49],49), increments mem[1,49], and transfers to row38.
6. row38 transfers to row41 only when the committed field count is four; otherwise it transfers to row44.

Thus mem[1,49] is not the row32 entry gate. The entry gate is mem[3,49].

## New non-duplicate Native input class

The paired two-field prefixes are deliberately not among QA31CT's 14 cases, QA31CS's listed raw streams, or QA31CZ's four six-digit inputs.

| Case | Exact bytes | Independent grammar | Expected output | Expected route |
|---|---|---|---|---|
| two_field_eof | ASCII `1 12345`, no LF | Invalid: two fields, not four | Seven -1 fields | EOF reflection -> row6 -> row29(mem3=1) -> row32(mem1=1) -> row35 -> row38(count=2) -> row44 |
| two_field_lf | ASCII `1 12345\n` | Invalid: two fields, not four | Seven -1 fields | row26 clears mem3 -> row29(mem3=0) -> row38 -> row44 |
| complete_lf | ASCII `1 12345 0 67890\n` | Valid four-field positive control | Seven fields from independent Native references | Direct-fill -> row38(count=4) -> row41 |

The two invalid prefixes differ only by the final LF. This isolates the physical EOF reflection from ordinary delimiter handling.

## Independent oracles and acceptance

- Independent lexical oracle: exactly four ASCII decimal fields are required. Either two-field prefix is invalid and must emit exactly seven -1 tokens.
- Independent valid-output oracle: one Native run of reference/work_counts.b98 plus two Native runs of reference/save.b98. The complete production candidate must match all seven fields exactly.
- Static oracle: a separate Python decoder checks the exact row6/row29/row32/row35/row38 instruction coordinates, stack-built offsets, memory addresses, and transfer targets.
- Physical oracle: complete per-step trace; consecutive ticks; fetched opcode replay against pinned source and all recorded p-writes; p/g operand, address, previous-value, result, and stack checks; explicit last-writer provenance for mem[3,49] and mem[1,49].
- Exactly three candidate Native runs and three independent Native reference invocations. No QA31CZ or QA31CT rerun.
- Resource gate inside the Native container: cgroup v2, cpu.max=100000 100000, memory.max=1073741824, pids.max=128, no usable IPv4/IPv6 default route, loopback-only interface.
- One-shot push gate is bound to the exact prior HEAD and exact commit message. No automatic retry. A failed run remains failed evidence; it is not retried without a new reason and changed test/runner evidence.

This QA gate does not accept Stage 1. It does not close the remaining functional, geometric-spaghetti, or global semantic-owner requirements.



## Native execution and independent audit — 2026-12-05

- Workflow run 47505340793; job 145628235921; conclusion SUCCESS.
- Artifact 15925764543, 690,790 bytes; ZIP SHA-256 a368fff5c1d7bde7db5d9f9ccf860223cebe5649cc425fe90c181f7ce3dda3e2. ZIP CRC: 47/47 members valid. The internal SHA256SUMS lists 46 members; all 46 hashes independently verified.
- The one-shot gate passed. Python 3 self-test, Python 2 syntax/static test and PyFunge load/hook preflight passed. Collector exit 0; independent auditor exit 0.
- Exactly three candidate Native executions and three Native reference invocations; total candidate trace length 52,282 steps. No QA31CT or QA31CZ rerun.

### Candidate traces

| Case | Input bytes | Steps | Time | Result |
|---|---:|---:|---:|---|
| two_field_eof | 7; ASCII 1 12345, no LF | 7,668 | 0.412 s | Seven -1 fields |
| two_field_lf | 8; same prefix plus LF | 8,660 | 0.452 s | Seven -1 fields |
| complete_lf | 16; 1 12345 0 67890 plus LF | 35,954 | 1.968 s | Exact match to three independent references |

For two_field_eof, row26 first reset mem[3,49] to zero at tick 2504. The final pending-token digit then caused row14 p at (248,14) to write one at tick 6704. Row29 read mem[3,49]=1 at tick 6851 and transferred to row32. Row32 read mem[1,49]=1 at tick 6971. Row35 wrote 12345 to (11,49) at tick 7210 and incremented mem[1,49] to two at tick 7306. Row38 read two at tick 7401 and rejected the incomplete arity.

For two_field_lf, row26 committed both fields; its final p at (344,26) reset mem[3,49] to zero at tick 8126. Row29 read zero at tick 8273. Neither row32 nor row35 appeared. Row38 read the committed count two.

For complete_lf, row29 read zero, row38 read four and transferred to row41. Candidate output exactly matched the concatenation of:
- reference/work_counts.b98 on the four-field input: 30086653, 30247123, 80236, 60333776, 3;
- reference/save.b98 on 1 12345: 170141183460469231731687303715884093382;
- reference/save.b98 on 0 67890: 67890.

### Physical limits and final classification

All three candidates recorded cgroup v2, cpu.max 100000 100000, memory.max 1073741824, pids.max 128, zero usable IPv4/IPv6 default routes and loopback-only networking. The independent audit replayed every fetched opcode against the pinned active source and every recorded p/g address, previous value, write/read result and stack effect; it also verified x/j transfers, trace SHA-256 and consecutive ticks.

QA31DD subgate: PASS. The row32 EOF entry and row35 append are physically demonstrated on the active source. This is not full Stage 1 acceptance: stage1_accepted remains false; the full functional and geometric-spaghetti gates remain open.
