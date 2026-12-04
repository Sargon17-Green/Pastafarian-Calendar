# DISCOVERY24 P2122 v1 — isolated integration contract

Date: 2026-12-04  
Project: PC-BRANCH-CLOJURE-DUTCH  
Status before the exact-SHA pilot: IMPLEMENTED CANDIDATE / NOT ACCEPTED.

## Exact opt-in scope

- Calculation day: -15055671
- Target day: -15055581
- Search budget: 128
- Target year: 5000
- Open/close gates: -15057703 / -15053459
- Month profile: 45 months, 4,244 days; profile SHA-256 6d64022344c04935e6423aa6f96b285098d35b9b5ecb4b8c57a4c7149773a134
- Prefix position: 2122
- Canonical rank: 6,764 decimal digits; SHA-256 160ca5c4a8ee5d0ec29c583a0d7ab91a71d8be4b7dc4c139ebaae066596dcff3
- Production group-billing cap: 13,056,276. The old legacy ceiling remains 5,000,000.

The new route is kies-prefixdatum-p2122-v1-opt-in. It is explicit and opt-in. No dispatcher, default path, fallback, or legacy ceiling is widened.

## Admission order

The adapter selects the real production year, profile, root count and rank. It streams the 6,955-byte frame as exactly two chunks (4,096 and 2,859 bytes). The P2122 raw gate verifies both exact chunk hashes and the rank-byte digest before any frame-rank parsing. The already-selected production BigInt rank is compared as decimal text to the gated bytes; no rank is decoded from the frame. Only then does the prefix engine check the versioned identity, compute the bounded prefix and select month names.

The generic streamed parser is bypassed only for :canonical-p2122-v1; the existing p520, p3332 and legacy paths remain unchanged.

## Explicit candidate resource limits

| Resource | Limit | Basis |
|---|---:|---|
| Scalar operations | 4,877,235,271,424 | Independent P2122 certificate |
| Bit work | 39,403,835,375,643,813,315,968 | Independent P2122 certificate |
| Numeric payload upper bound | 344,031,454 bits | 341,474,302 shape + 2,557,152 cache-key allowance |
| DP cell writes | 11,000,000 | 9,918,997 independent writes + 10.9% margin |
| Whole-call wall watchdog | 300 seconds | 229.8-second planning estimate + 30.5% margin |
| Whole-call heap delta | 256 MiB | Retains the previously exercised hard cap |
| Native cgroup memory | 768 MiB | Live cgroup v2 measurement |
| Swap | 0 | Live cgroup v2 measurement |
| CPU | 200% / two cores | Live cgroup v2 measurement |
| JVM heap | 512 MiB | Leaves headroom below the 768 MiB cgroup cap |
| Native service runtime | 660 seconds | Bounds two required full-prefix calls plus setup |

The numeric payload certificate is not a claim about JVM heap or RSS. Heap, RSS, cgroup peak, swap and watchdog remain separate measured gates.

## Required pilot gates

1. Preserve the already completed raw-admission mutation run (6,955 byte mutations) and selector/root/transport run with live cgroup snapshots and separate OOM/deadline controls. These are not Native date/DP evidence.
2. Generate the five-field oracle from the independent normative oracle and two separate Python prefix decompositions (descending in-place insertion and gap convolution). Verify exact cap, cap-minus-one refusal, and the original legacy five-million refusal.
3. Run the Stage 1 regression suite after the oracle is generated.
4. Run one exact-SHA Native pilot: five-million refusal at position 19, P2122 cap-minus-one refusal at position 2,122 before month-name selection/date output, and exact-cap production date success. Enforce the explicit limits above and preserve logs, cgroup snapshots, exit status and EDN.
5. Keep Stage2 OPEN. No Stage2 acceptance, merge, main update, or release is authorized by this pilot.

## Acceptance boundary

A successful exact-cap Native pilot establishes only the P2122 v1 opt-in result under this contract. Stage2 acceptance still requires the project's original complete Stage2 acceptance gates and separate adjudication.
