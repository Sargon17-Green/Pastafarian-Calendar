# B03 — 28-year independent Native traversal differential

Date: 2026-12-05  
Project: PC-BRANCH-WAT-SPANISH  
Branch: WAT+Español  
Baseline HEAD: 94841c5b892075b8fd51e4a7fc12df07b0819c75  
Locked normative WAT blob: 70267bb5730678f81d6138a2224d6b8d9a193eb8  
Scroll source: Sargon17-Green/pastafari-calendar@73a3ff88d34133a002f9bf6151fcdf3452b7b777, blob 291353f4e5a83bb3d958b7f98e32040ee00b9f8a.

## Why this gate exists

The original WAT traversal run 46204871823, job 141165120947, checked out b83ca0a9037e27690b50d1c42793a683e24ae300. Its artifact 15287127651 was downloaded and independently checked: 14,292 bytes, SHA-256 4cc772729a064fb6659c2f3c535ae90d369c00d106c7c41b87af8965bc62491d, ZIP CRC 11/11. The 100-record batch hit its 60-second watchdog after emitting 28 records; this was a timeout, not a semantic assertion or memory-cap failure.

The first emitted Native record already diverged from the independent Scroll oracle:

| Field | Independent oracle | Original WAT |
|---|---:|---:|
| Year | 5000 | 5000 |
| Opening index | -4 | -5 |
| Closing index | 4 | 6 |
| Opening day | -15057703 | -15058333 |
| Closing day | -15053459 | -15053411 |
| Length | 4244 | 4922 |

The source audit found the cause in r_add_small: it writes the small operand into $TMP1 before calling r_add; the initial_bowls call at source line 464 passes $TMP1 as the input operand. The helper therefore overwrites its own input. The prior isolated export diagnostic showed the expected six initial bowls [87617,136163,289447,724205,944789,1907167] versus the original copy's [2,4,6,8,10,12]. This explains the downstream selector and year-boundary divergence.

## QA-only correction and scope

The test runner creates a temporary copy of the locked WAT, reserves $TMP8 at address 4672, and changes only the scratch operand in r_add_small from $TMP1 to $TMP8. The original WAT blob must remain exactly 70267bb5730678f81d6138a2224d6b8d9a193eb8. QA exports exist only in the temporary copy. No production source, bootstrap, catalog, public ABI, main, merge, release, or Stage03 changes are in scope.

## Measurable contract

1. **Independent input:** fixed work day -15055671; the Python oracle is derived from the pinned Scroll source and does not import, parse, or execute WAT.
2. **Oracle chain:** compute the year-5000 anchor and the first 27 previous-year records using the Scroll's seal-12 rule. Expected records cover years 5000 through 4973 inclusive. The oracle emits all records from its existing 5001-step arbitrary-precision chain; the test consumes only the first 28.
3. **Native traversal:** compile the temporary alias-safe WAT and call wide_year5000, followed by 27 sequential wide_previous_year calls on the same fixed foundation day.
4. **Five year-record fields:** compare year number, opening index, closing index, opening day, and closing day exactly for every one of the 28 records. Derive and compare length separately.
5. **Structural invariants:** each year length is 252..5778 days; the gate-index distance is at least 6; each older year's closing index/day equals the newer year's opening index/day; opening day is excluded and closing day included; source year records and the fixed work-day input remain unchanged after each transition.
6. **Resource bounds:** Node heap 256 MiB, sampled process RSS ceiling 1 GiB, Native watchdog 300 seconds. Any timeout, memory termination, mismatch, or missing record fails the QA gate. Sampled RSS is not described as a hard OS memory limit.
7. **Evidence:** preserve the exact commit identity, locked source and temporary-copy hashes, full independent year-oracle.jsonl, expected.json, Native stdout/stderr, and execution receipt in the workflow artifact.

## Acceptance boundary

A pass means only that the temporary alias-safe WAT copy matches the independent Scroll oracle for these 28 five-field year records and the already-defined focused B03 alias/sauce/selector/directional probes. It is not public five-date-field acceptance, production integration, B03 whole-stage acceptance, Stage02 acceptance, or authorization for Stage03, main, merge, or release.
