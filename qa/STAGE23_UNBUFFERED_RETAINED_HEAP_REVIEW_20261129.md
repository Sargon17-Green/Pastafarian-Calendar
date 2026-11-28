# Stage23 exact interleaving acceptance and retained-heap feasibility (2026-11-29)

Scope: PC-BRANCH-FALSE-ARABIC, FALSE+العربية. QA evidence review only. No Stage23 overall acceptance, production changes, Stage24, merge, or release.

## Exact unbuffered native gate — ACCEPTED (scoped)

Workflow HEAD ddc788dd982589902ef1df15e885baac078e4f59; source pin 422874de123623dc262eecc80e3624fc9f02c281, tree 8ba5240a7578834eb7a8728c73e128044fea68ce; runtime eb3135565a8670cced3f6bbca4dbf7b014c45634.
Auto-push run 46190011117, job 141118427437, completed success; artifact 15281421470, 42186 bytes.
ZIP SHA256 b25a63ef974f01a4591258e6cced31b199b1e8788cbe38ae9c7b497ef1fdc656 independently recomputed; all 51 ZIP entries CRC checked. Exact original and program bytes identical, program SHA256 b02b8d24649189785874b463e000a98479c360cd6dafee9542d2b57b4ec93b38, stdout SHA256 c966ade0adfe072c85201e8126a50ed92d25981818c7f545aefdad7b823f0c8a, empty stderr SHA256 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 independently recomputed. Preparation receipt matches source/runtime/program and 183 prepared assertions. Exact LSB decoded independently to 81582728. Exit 0, elapsed 569.238 s, AS 2147483648 bytes, watchdog 600 s unchanged.
569 samples: peak RSS 1911844 KiB, peak VM 1916204 KiB. First complete stdout sample at 465.195 s, RSS 1909688 KiB, VM 1914048 KiB, CPU 46272 ticks at 100 Hz. Final sample 568.238 s RSS 8404 KiB, VM 12764 KiB, CPU 56518 ticks. 104.043 s from first observed complete output to exit; this is a measured interval, not an exact cleanup start time. Prior exact buffered timeouts remain historical failures; no retroactive PASS.

## Retained heap double-full: do not launch unchanged

Pinned production src/bigint.false blob 1e8de1147ba46cd0eb75a47f24673bbd9783946f defines a as append-only (z increments), g/h absolute-address access via pick; op40 at src/monster_bootstrap.false blob f3e51dabc3c4afc95ad75ea79c572f5024f75a38 restores the parent frame but does not reclaim intermediate cells. The original fixture explicitly pops the heap only at its very end. Pinned runtime src/stack.c uses realloc for contiguous struct token storage; src/token.h and src/slice.h give 24 bytes/token on ordinary x86-64 LP64 ABI (enum plus aligned union containing two pointers). Observed VM is consistent with this size. This is a static ABI derivation, not a separate Native sizeof measurement.

For two identical signed MIN/MAX full calls in one retained heap, absent offset-dependent allocation changes:
- Fresh case: 81582666 cells (two historical independent fresh runs). Bootstrap 41 cells, input records 10+9+2=21 cells. Estimated op40 increment 81582604 cells.
- At 24 bytes/token, maximum theoretical heap cells under 2 GiB AS is floor(2147483648/24)=89478485, ignoring all other memory.
- Two fresh inputs plus two equal increments: 41+42+2*81582604=163165291 cells; token array alone 3915966984 bytes (~3.647 GiB), before overhead. Remaining theoretical capacity after first full is only 7895819 cells.
- Timing also risky: exact interleaving first complete sample 465.195 s, remaining time 134.805 s before 600 s, even before final cleanup. This is an extrapolation, not a lower bound on time for a future runner.
- No actual retained double-full run; no fabricated RED. The estimate assumes same allocation count at a different base; source inspection supports append-only behavior, but exact relocated count has not been independently executed. Existing limits not relaxed.

## Next (within Stage23)
Audit allocation lifetimes in same-branch op40/dependencies and quantify per-stage allocation deltas using independent static/counted QA, not a second full unbounded run. Design a bounded reclamation/compaction candidate only if existing immutable external handles, input records, frame registers, freshness and disjointness can be preserved. Require small Native retained-handle tests and independent oracle before any production promotion; then verify exact retained double-full under unchanged 600 s/2 GiB. No automatic acceptance or implicit permission to expand memory/time or weaken contract.
