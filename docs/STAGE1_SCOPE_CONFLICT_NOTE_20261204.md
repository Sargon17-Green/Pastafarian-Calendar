# Stage 1 scope conflict note — production five-field RTL versus test-only oracle (2026-12-04)

DECISION_REQUIRED / RESEARCH_ONLY / NO_WAIVER / STAGE1_OPEN_NOT_ACCEPTED

Reviewed at branch HEAD `2e4d0b679c16c121852fe1fafda17e79048c0682`. This note records an internal contract discrepancy; it does not choose on behalf of the owner, amend the acceptance matrix, or authorize production changes.

## 1. Normative branch README

Current `README.md` blob `23ba184c56a4a2faa9672e4d7c262a91888a12e0` states:

- Stage 1: 17 cutlet names + 47 month names, all to be verified, plus an independent SystemVerilog oracle.
- Stages 2–53: 26 DISCOVERY/PATCH pairs.
- Stage 54: integration.
- It separately says the production oracle is not used; `rtl/pcal_stage1_bootstrap.sv` is only the Stage-1 request/register bootstrap, cannot yet calculate calendar dates, and therefore sets `date_valid=0`.
- `tests/pcal_stage1_oracle_pkg.sv` and `tests/tb_sauce_foundation.sv` are test-only.

This allocates the complete production integration later than Stage 1 and distinguishes the independent test oracle from production RTL.

Source: https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/2e4d0b679c16c121852fe1fafda17e79048c0682/README.md

## 2. Acceptance matrix

Current `docs/STAGE01_ACCEPTANCE_MATRIX.md` blob `6cf0e276ff11791f209915dd3a6fe7d468c3625c` begins with this structured gate:

- 1.2 base request/ready RTL;
- 1.3 basic arithmetic test-only oracle;
- 1.4 independent sauce intermediate test;
- 1.5 reset/in-flight recovery;
- 1.6 64-entry source-language catalog;
- 1.7 linguistic evidence and qualified approval;
- 1.8 “Whole-calendar independent oracle” requiring year/gates/weaving, exact five fields, and all normative witnesses;
- 1.9 CI/native simulation;
- 1.10 contract completion after all prior items pass.

The structured 1.8 criterion says **independent oracle**, not production RTL. However, later narrative sections of the same matrix repeatedly say that production RTL cannot yet output the canonical five-field tuple and list production five-field RTL/date_valid as an outstanding Stage-1 blocker. That creates a real discrepancy between the README's stage allocation and later matrix prose.

Source: https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/2e4d0b679c16c121852fe1fafda17e79048c0682/docs/STAGE01_ACCEPTANCE_MATRIX.md

## 3. Owner choices

### A — Preserve the original staged allocation (recommended, not adopted)

Interpret Stage 1 according to the README and the matrix's structured gate labels: the five-field **independent test oracle** must be complete and natively verified under 1.8, but production RTL need not yet implement the five-field calendar converter. The bootstrap remains explicitly incomplete with `date_valid=0`; production integration remains in the later integration stage. This does **not** waive 1.6/1.7/1.8/1.9/1.10, the 64 qualified language approvals, or any required native CI evidence. Stage 1 remains OPEN until all applicable gates pass.

Why A is the better textual reconciliation: it follows the explicit README stage sequence, preserves the distinction between test-only oracle and production RTL, and reads the top-level 1.8 criterion literally. It avoids moving Stage 54 integration into Stage 1 by implication.

### B — Make complete production five-field RTL an additional Stage-1 gate

Treat the matrix's repeated production-RTL statements as controlling over the README's stage allocation. Require synthesizable production RTL to return the full canonical five-field tuple and valid date status before Stage-1 acceptance. This expands Stage 1 beyond the README's stated bootstrap/oracle/catalog allocation and may duplicate or pull forward the planned Stage-54 integration. If chosen, the owner should explicitly reconcile the README, matrix's structured 1.8 criterion, and integration-stage contract before implementation.

## 4. Current technical facts and guardrails

- Production source remains unchanged; `rtl/pcal_stage1_bootstrap.sv` remains bootstrap-only with `date_valid=0`.
- The accepted H45, H11-root/table, 25,007-day join, and linked 20,763-day / 103,815-field QA evidence is test-only evidence and does not establish production RTL completion.
- Stage 1 remains OPEN / NOT_ACCEPTED. No matrix or README change, production RTL change, ASIC work, Stage 2, main, merge, or release is authorized by this note.
- The owner must explicitly choose A or B. Until then, do not infer a waiver, alter the production source, or mark Stage 1 accepted.
