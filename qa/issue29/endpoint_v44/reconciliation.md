# V43 and R27-D ledger reconciliation — 2026-12-04

## Decision

Keep the two ledgers separate. Do not migrate V43 rows into R27 chunks or comparisons, and do not replace the R27 CrashStore with V43.

V43 is a bounded offline receipt-ingestion ledger for exactly four already archived V42 Ada adapter witnesses. Its accepted rows bind a sequence, request ID, logical key (source commit, binary SHA, c, t), evidence hash and seven output fields. It does not schedule work, own a live child, maintain a year plan, enumerate an engine inventory, or compare complete years.

R27 CrashStore (qa/soak-readiness-20261114, commit 1222d2c7a42c1ca7ca40a7d3c0b6647a937f5dda) is the governing whole-year evidence ledger. It binds an immutable plan, years and boundaries, engine/source identity, ordered chunks, exact raw stdout, normalized JSONL, native execution receipts and original process-chunk links. It has distinct quarantined pilot tables and a durable first-incident halt. The two-lane scheduler in this branch remains a deterministic state-machine prototype; OS process supervision is a separate gate.

## Why V42 is not an R27 year chunk

The V42 archive contains four focused (c,t) observations from one versioned Ada source and one binary. They are not a complete year, not a baseline/candidate engine pair, not a contiguous planned chunk sequence, and not evidence for a complete-year comparison. The archive's Linux binary identity and V43 offline schema do not satisfy the R27 native source-engine chunk import contract. The existing supervised_two_day_pilot_witnesses table is not a generic bucket for arbitrary focused witnesses; its native_pairs=2 semantics must not be repurposed.

Therefore:
1. V43's four accepted rows remain in their own immutable V43 evidence archive/ledger.
2. R27's chunks, native_receipts, original_process_chunk_links and comparisons remain untouched by V42/V43.
3. No annual or independent-engine credit is created by this reconciliation.
4. If a future cross-ledger bridge is justified, it must be a new, explicit, namespaced quarantined-witness schema and importer, with no path into year chunks or comparisons absent a separate acceptance decision.

## Windows preflight scope

The V44 Windows runner is infrastructure-only:
- V43 receipt-ingestion crash/replay tests on archived V42 bytes;
- existing R27 CrashStore and scheduler/validator tests using synthetic fixtures;
- MSYS2 UCRT64 GNAT/GPRbuild/GNATCOLL-GMP compile/link of the already admitted V40 adapter, with the adapter executable never run;
- a separate GMP arithmetic smoke executable (not a calendar call);
- Win32 Job Object API readback and bounded child-process fixtures (not a converter).

CPU_RATE=500 is a Job Object configuration readback, not a measured 5% CPU-enforcement claim. The run is GitHub-hosted Windows Server 2025, not the user's local Windows machine. It does not lift STOP_NEW_NATIVE_SOAK_DISPATCH, issue #29's first-difference hold, or any Stage42/production/soak gate.
