# QA31CY integrated synthetic receipt regression — 2026-11-29

Project PC-BRANCH-BEFUNGE98-KYRGYZ. Tested exact parent 641efe37a3a793a2f8ad3927ea433a01e7c9baba. Live branch qa-befunge98-stage1-order-isolation-20261008 matched parent; repository Actions head_sha query returned zero runs. No dispatch.

Local Python 3.13.5, 20-second per-command timeout. Git blob identities reproduced before execution:

- core feab76b12a23e05ef3890c2ce9cd904fd1d1f22e
- direct helper c3fec8effb049a5fb0f52271410b56ae31f5e050
- literal receipt regression 0c687adc5096242d46ec906651ed779cf303cbaa
- fixed receipt regression 386806cff5ca4965aa762ddd7c3b8e2f5e973614

py_compile passed. Core --selftest: 12/6 base, 10/31 literal walk, 4/32 direct helper (positive/rejected). Existing literal regression 1/4; fixed regression 25/75; both exit 0. Integrated log SHA256 b9a8d4c06f85a8463cedba3ef8d150cd998f8bdf8f8551213b76a0e64ff608c9.

New qa31cy_direct_successor_regression.py: Git blob b5bf79a2a07baa768242926c9e5ed043084b6976; SHA256 725a7b101838fdbc6aa2554c0a1e31ebb0e9e334ca8ccef877c71564691138e9. Four synthetic literal-prefix receipts with complete local p/g/x/j command-return segments; four independent fixed executable endpoints. Each hostile receipt recomputes gzip digest and event counts. 4/4 positive, 32/32 rejected, exit 0. Eight variants per opcode: early halt, wrong executable endpoint, queue, invert, string mode, delta, missing dispatch, entry-state drift. All four drift variants fail specifically on direct local dispatch pre-state. First draft had a shared-list alias that accidentally changed physical continuity; corrected by detaching snapshots before the final run. Final direct-receipt log SHA256 79828fb564fa23be85e9ca13a99c1910511c0b8cf640ff814bff4a167c434632.

Scope: 56 positive and 180 hostile control executions across six groups; not distinct production cases. No PyFunge/native runs, no new CI, no stack lineage, scan-event completeness, nested k or complete block/mutation proof. Stage1 OPEN; 662 unresolved unchanged. No production files changed.

NEXT: stack-dependent conditional/string-mode successor with source/runtime-pinned semantics and fresh positive/hostile controls, then scan-event completeness, nested k, block frames and mutation paths; reconcile frozen 64/17 inventory/output/owner map before bounded nine-shard workflow (<=50s/case, <=15m/job).
