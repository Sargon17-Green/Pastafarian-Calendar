# Stage12 DISCOVERY06 — historical visible-only prior resolver

PROJECT_ID: PC-BRANCH-SQL-TAMIL  
Branch: SQL+தமிழ்  
Base checkpoint: bdd1f24ce95581b7ca26040951ecfa1864062a86  
Accepted Stage11 tested SHA: 41ebcf239be2392d33e6d13dc5c17c47a0493ac0  
Stage11 acceptance report: artifacts/stage-11/STAGE11_PATCH05_ACCEPTANCE_20261204.md  
Canonical source: original 06-implementation-prompt.md, 2026-08-26, lines 703–707, 967–968, 3604–3619.

## Purpose and isolation

DISCOVERY06 reconstructs the historical resolver exactly: `legacyPrior(dropStore,i,back)` reads `dropStore[i-back]` only. It does not know about hidden drops. PostgreSQL one-based array indexing returns NULL for zero, negative, and out-of-range subscripts.

This is a separate historical route. It does not replace, modify, or weaken Stage11 PATCH05. Stage11's reversed hidden store remains `[hidden7,...,hidden1]`; the accepted `hidden_value_patch05` continues to read `store[8-k]`. The Stage11 corrected visible route and current production route are independent controls.

## Measurable contract

- Inputs: one-based visible prefix; real visible indices 1..46; back offsets exactly 1, 3, and 7.
- Direct index oracle: 46 × 3 = 138 lookups; 11 nonpositive slots (1+3+7) and 127 positive slots. The historical resolver must return NULL for exactly the 11 nonpositive slots and the indexed visible value for all 127 positive slots.
- Corrected Stage11 control: same 138 slots, with nonpositive slots mapped to hidden k=1-slot and the reversed store indexed by 8-k. Distinct hidden values make all 11 corrected results observable and non-NULL.
- Four frozen Stage10 day-pairs: foundation_equal (0,0), before_after (-3,2), after_before (2,-3), and modulus_gap (0,170141183460469231731687303715884105727). Use the frozen independent Stage10 normative 184-row oracle; do not generate expected calendar values from candidate functions.
- The full legacy visible chain is expected to produce 46 NULLs per case. At i=1, p1/p3/p7 include nonpositive indices; the seed expression therefore contains NULL and `save_value` is STRICT. The resulting NULL enters the prefix; every later i reads it at i-1, so NULL propagates through all 46 drops. This is a derived expectation, not an observed result until the bounded PostgreSQL run completes.
- Stage11 corrected route and current production control must each remain non-NULL and match the independent normative oracle for all 184 rows.
- Preserve all Stage01–11 regressions, 28 hidden controls, 184 Stage11 corrected values, prior function definitions, source locks, and 4/4 production isolation.

## Runtime and evidence

The Stage12 workflow uses separate `baseline_ref` and `candidate_prod` databases in PostgreSQL/psql 17.12, one isolated Docker container with no network, 2 CPUs and 2 GiB RAM, 600-second statement timeout, and a 900-second bounded step timeout. It archives raw SQL output, per-row CSVs, exit codes, source locks, and SHA256 manifests.

Stage12 remains a DISCOVERY/expected-RED stage. No Stage13/PATCH06, main, merge, reset, release, or publication is included in this change.
