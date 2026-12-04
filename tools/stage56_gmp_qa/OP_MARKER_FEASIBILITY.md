# Stage56 / year 5001: stopped-syscall operation-marker feasibility (2026-12-04)

PROJECT_ID: PC-BRANCH-PHP-MALAY. QA-only; no production modification or acceptance.

## Exact source inspection

Production fcaf1674d2c4125b6794fd37312f68d11aa2a8dd; interleaving blob 05a348188f1752c8f10699ea7b76ecd24ad44238; BigInt blob 3ec9a816ed2c704998018abab36efa5a8e98d20c. Existing witness/guard QA parent b25748fd1c9b986681901259673a433973d804de. Previous run 47306006395/job 144949061777 completed failure WORKTREE_DIFF_SCOPE_AFTER_RUN; artifact 15826329802 API and log digest agree 9693bd4d0e187dcb85e4ce2ae919f514549738f6c63c2ddb182410d565455d59 (archive not independently downloaded in this turn).

With r=q-1, m=monthLength, the non-fused row recurrence is C[q]=C[q-1]+w[q]*following[m+q-1], w[1]=1, w[q+1]=w[q]*(m+q-2)/q. Exact division. BigInt mul may allocate recursively (Karatsuba when both operands exceed 32 limbs) or use schoolbook, add allocates limb arrays, mulSmall and divSmallExact create limb arrays too. Row location alone does not distinguish these operations, array initialization, assignment, destruction, or marker overhead. Fused branch must be excluded explicitly before attributing a non-fused operation.

## Controlled transport preflight

op_marker_preflight.py at ee513e9a8ce4924c3c98d3e5c1ec64d065fa42d3; Git blob 19b28260fdf3f9d9e7254e48fe5a927a31dc70f2; locally run exact blob SHA256 9d102f2cd15409a79d1678d41117b41f23979779faa928e6a1ab9e3439c76df5. Local Linux x86_64, PHP 8.4.24 CLI FFI; NOT runner PHP 8.3.37. Python compile PASS. 512 MiB AS, 10s CPU, 25s alarm, 1 MiB file limit, 20000 syscall stop cap; tracer outside tracee caps. PHP uses a fixed 20-byte buffer; parent reads it while tracee is stopped at actual failed 1 GiB mmap. Synthetic op IDs 1=mul, 2=add, 3=mulSmall, 4=divSmallExact, 0=outside/unknown. No actual BigInt operations in this preflight. q values here are synthetic (chosen at recorded q_max; not actual failure iteration). First prototype hit SIGSEGV on casting MAP_FAILED pointer; isolated reproduction confirmed it, and the x86_64 FFI declaration was changed to intptr_t return. Final test succeeded. It does not prove the FFI marker is allocation-free.

Exact final stdout (SHA256 1c9f980ad541cc8ca5792db8e5bf1cd8c106463db89c1f83dcce8c718d307d7a, LF terminated):
```json
{"observations": [[0, 0, 0, 0], [8, 20, 2511, 1], [8, 20, 2511, 2], [8, 20, 2511, 3], [8, 20, 2511, 4], [24, 17, 2154, 1], [24, 17, 2154, 2], [24, 17, 2154, 3], [24, 17, 2154, 4], [0, 0, 0, 0]], "php_exit": 0, "provider_run": false, "syscall_stops": 2787, "verdict": "SYNTHETIC_MARKER_TRANSPORT_PASS"}
```

## Next controlled isolated allocation experiment, before any provider dispatch

The chained expressions must not be split in production or assumed equivalent for allocation purposes. Preflight on the exact CI PHP version/FFI capability; fail closed if unavailable. On pinned BigInt source alone, use independent Python int oracle with positive operand vectors spanning limb counts 1, 24, 32, 33, 64, 128 and larger representative widths, exact small factors/divisors. Compare original chained expression to isolated marked arithmetic, exact result equality, process status, counts of mmap/brk/mremap and allocated/peak bytes under identical limits. Include marker-only control, unmarked control, and failure-in-marker negative. No provider fixture from another branch; do not claim synthetic operand widths reproduce real 5001 allocations. Fix marker ABI and magic; validate PID, bounds, sequence, and zero/outside state; mark only (8,20) and (24,17), q in 1..q_max, no per-cell I/O or unbounded trace. Treat ambiguous marker update or missing/unreproduced failure as unknown, never as a repair. A fixed memory address does not prove unchanged allocations or timing. If controlled comparisons show perturbation, use isolated allocation evidence only and do not dispatch a misleading provider trace.

Only after static and synthetic controls succeed, and scope receipt and all pinned resource/structure/differential gates are preserved, consider exactly one new 5001 QA run, never 4999/5000. No provider run this turn. No full CI, no Native provider acceptance, no Stage56 acceptance, no merge/main/release. Production head unchanged.
