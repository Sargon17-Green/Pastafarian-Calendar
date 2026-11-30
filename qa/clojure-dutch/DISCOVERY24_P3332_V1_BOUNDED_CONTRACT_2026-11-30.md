# DISCOVERY24: bounded canonical p3332 v1 contract

**Status:** design contract only. No p3332 production implementation, Native run, or Stage 2 acceptance is claimed here.

**Project:** \`PC-BRANCH-CLOJURE-DUTCH\`  
**Design authority:** owner-approved Alternative B (2026-11-30), staged after the narrow p520-v2 gate.  
**Design baseline:** p520-v2 Native/verify jobs on source SHA \`1c9fefa38e6c7cd8dc796fc9d5aadf22d320b59a\`, run \`46521115920\`. The p520-v2 pilot and verify jobs completed SUCCESS; the full Stage 1 regression job \`142209832859\` was still IN_PROGRESS when this design was written. Its result remains a separate exact-SHA gate.  
**Stage 2:** OPEN; this document does not accept Stage 2.

## 1. Canonical p3332 input identity

This is one explicitly whitelisted canonical case, not a general expansion of Alternative C.

| Field | Required value |
|---|---:|
| Canonical case | \`shifted-minus-23\` |
| Year | 5000 |
| Calculation day | -15055694 |
| Target day | -15055694 |
| Open gate day | -15059026 |
| Close gate day | -15055326 |
| Month count \(m\) | 41 |
| Profile day sum \(N\) | 3700 |
| One-based prefix position \(p\) | 3332 |
| Rank decimal digits | 5704 |
| Rank bit length | 18946 |
| Search budget | 128 (retain the existing default) |

Canonical profile, in order:

\`[120, 35, 26, 28, 117, 97, 81, 20, 120, 90, 123, 100, 122, 57, 87, 82, 123, 122, 75, 59, 119, 110, 104, 103, 82, 121, 87, 83, 94, 104, 48, 116, 28, 107, 112, 90, 111, 66, 119, 91, 121]\`

Fingerprints (SHA-256 over comma-separated decimal profile and decimal rank text, respectively):

- Profile: \`b290832a92b40ad3233d5c13d7ea73b8e891d22a5a98c7d756d3febe29df35c9\`
- Rank: \`cbae80b00460b3032e1ecb803ed6310750fded100208a6440977cd802c51c819\`

The expected independent full-prefix fingerprint is \`1ac0ecade1ffc8a722df5307ecf4836bd3a511db60aca4678035c31148d02d37\`; the terminal label/day are month-id 17 and day-in-month 110. The five-field date tuple must be calculated by the independent normative oracle during Native QA; it is deliberately not guessed or copied from the two-field prefix witness.

The canonical streamed frame is 5,879 bytes at these inputs and must be delivered in chunks no larger than 4,096 bytes (two chunks for this case). Do not allocate a full weaving or materialize the complete word.

## 2. Billing contract and refusal preservation

Two independent suffix-count decompositions in the verified original seven-case artifact agree on:

- Full p3332 shared-group charge: **8,579,804**.
- Full prefix digest and terminal label/day above.
- Historical legacy first refusal at position 28 (prefix length 27): billed-before 4,946,776; next charge 73,461; required total 5,020,237; refusal-prefix SHA-256 \`4d650e4cc4d56f25f8236c377f14a91e36a0a3c06237e7b61f3954853e8de062\`.
- Independent in-place insertion DP writes: 6,018,028.

The new opt-in case must admit exactly \`8,579,804\` and refuse \`8,579,803\` before returning any date. The existing legacy ceiling remains **5,000,000** and the old \`rang/prefix-op-rang-begrensd\` route must still refuse with \`:bounded-prefix-budget-unproven\`; no fallback from the new route to the legacy route is allowed. Do not change the legacy ceiling, the 128 search default, or the public dispatcher.

The outer owner-approved planning maximum remains 14,000,000 across the staged canonical cases. It is not a substitute for the exact p3332 per-case cap.

## 3. Admission certificate and proposed one-case resource envelope

For \((m,N,p)=(41,3700,3332)\), the existing analytical certificate formula yields:

| Quantity | Certificate | Proposed p3332 pilot ceiling |
|---|---:|---:|
| \(B\) | 44,432 | 44,432-derived |
| \(W=2B+2\) | 88,866 | 88,866-derived |
| \(Q=1+(p-1)m\) | 136,572 | 136,572-derived |
| Scalar primitive upper bound | 5,566,966,253,824 | 5,600,000,000,000 |
| Bit-work upper bound | 703,427,984,782,694,736,170,240 | 820,000,000,000,000,000,000,000 |
| Payload upper bound | 1,311,791,198 | 1,550,000,000 |
| Independent DP cell writes | 6,018,028 | 11,000,000 |
| Shared-group charge | 8,579,804 | 8,579,804 exact |

These are **proposed p3332-only pilot ceilings**, not global or default limits. The scalar certificate has only 33,033,746,176 headroom (about 0.59%); this narrow margin must remain visible in telemetry and must not be silently widened. The bit and payload margins are about 14.22% and 15.37%, respectively. If the certificate or measured counters exceed a ceiling, refuse and diagnose/optimize; do not repeatedly raise limits.

The p520-v2 Native success measured 81.8129 seconds, 49,492,144 bytes raw sampled heap delta, and 3,656,684 DP writes. The p3332 independent DP-write count is 1.646x p520. A linear planning estimate is about 134.65 seconds. For one bounded p3332 pilot, propose:

- Per-call wall watchdog: 180 seconds (a provisional ceiling derived from the p520 measurement and the 1.646x DP-write ratio; not a measured p3332 result).
- Raw sampled heap-delta ceiling: retain 268,435,456 bytes.
- JVM heap cap: 512 MiB.
- Hard process timeout: 600 seconds for the complete Native QA process; workflow job timeout: 15 minutes.
- LRU cache maximum: retain 2,048; frame maximum: retain 176,120 bytes; stream chunk maximum: 4,096 bytes.

The per-call watchdog and process timeout are independent safeguards. If the one-shot run exceeds them, stop and optimize; do not silently weaken either limit.

## 4. Required implementation shape

1. Add a separate versioned contract identifier \`:canonical-p3332-v1\` and an explicit opt-in date-adapter entry point (for example, \`kies-prefixdatum-p3332-v1-opt-in\`). Do not broaden the legacy/default API.
2. Check the calculation-day, target-day, and search-budget tuple before date selection. After selection, require the exact year/open/close/month-count/day-sum/position tuple above.
3. In the prefix core, require the exact canonical profile and rank fingerprints and \(p=3332\) before rank decoding or expensive work. The rank is produced by the real production selection path; do not inject a fixture rank into production code.
4. Keep p520 and legacy limits unchanged. Pass p3332-specific admission, scalar, bit, payload, DP-write, wall, and heap limits through the per-call context; do not mutate global limits.
5. Check the certificate and resource admission before DP allocation/work. Resource refusal must occur before rank decoding and before any DP-cell write. Preserve telemetry for the selected contract.
6. Keep the Alternative C frame streaming path, 4,096-byte chunk ceiling, and no-full-weave invariant.
7. Do not change \`maandrang.clj\`, the public dispatcher, main, or protected branches.

## 5. Required QA and exact-SHA acceptance

The p3332 pilot is one expensive category per push. The same exact SHA must carry:

- Independent canonical input generated from the real date-selection path, with source SHA, profile, rank, and date anchors.
- Independent gap-convolution and in-place insertion oracle results. They must agree on full charge, full-prefix SHA, month-id/day-in-month, cap-minus-one refusal, and the legacy 5,000,000 first refusal.
- Native exact-cap success at 8,579,804, with all five date fields equal to the independent normative oracle and the expected prefix witness.
- Native cap-minus-one refusal at 8,579,803, with no date output.
- Legacy 5,000,000 refusal preserved; no fallback.
- Malformed profile/rank/date/position rejection and an end-to-end resource-refusal boundary test; resource refusal must precede rank decoding and DP writes.
- Telemetry proving wall, heap, scalar, bit, payload, DP-write, chunk, and no-full-weave limits.
- Full Stage 1 regression and the existing exact-SHA verify job on that same commit.
- Artifact CRC, SHA-256, run/job IDs, and checkout SHA verified before any PASS claim.

The p3332 pilot does not run p2122 and does not run the seven-case E2E suite. Stage 2 remains OPEN.

## 6. p2122 is a separate later design, not inherited limits

The p2122 case is \((m,N,p)=(45,4244,2122)\), year 5000, calculation day -15055671, target day -15055581, open gate -15057703, close gate -15053459. Its profile/rank fingerprints are \`6d64022344c04935e6423aa6f96b285098d35b9b5ecb4b8c57a4c7149773a134\` / \`160ca5c4a8ee5d0ec29c583a0d7ab91a71d8be4b7dc4c139ebaae066596dcff3\`; rank length 6,764 digits and bit length 22,469. Independent preflight records full charge 13,056,276, DP writes 9,918,997, full-prefix SHA-256 \`7d6f42ab49adcad39e8c24405d2e5c2ed01bbd03d4dfe5dcd136cd8916b4b243\`, and terminal month/day 33/68. Its legacy first refusal is position 19, required 5,061,345.

Its analytical certificate is \(B=50,962\), \(W=101,926\), \(Q=95,446\), scalar 4,877,235,271,424, bit-work 810,722,473,090,408,357,728,256, and payload 1,549,110,142. Against the p3332 candidate ceilings, bit-work has only about 1.13% headroom and payload only 889,858 bits (about 0.057%); the 11M DP-write ceiling has 1,081,003 writes of headroom. Therefore p2122 requires its own admission/resource review after p3332 acceptance. Do not inherit or activate p3332 limits for p2122 without that separate review.

## 7. Current gate state

- p520-v2 focused Native and verify jobs on \`1c9fefa38e6c7cd8dc796fc9d5aadf22d320b59a\`: SUCCESS; artifact \`15427597263\`, ZIP SHA-256 \`d20f9b49ab6f1b109a3fbd938a183dacdb54eaaf21a0abeb67d78e5f9f105e7d\`.
- The same run's full Stage 1 regression job \`142209832859\` was still IN_PROGRESS at design time; its result is not inferred here.
- p3332: design only; implementation and Native not run.
- p2122 and seven canonical E2E: not run.
- Stage 2: OPEN.
