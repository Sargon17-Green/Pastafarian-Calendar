# DISCOVERY24 — bounded canonical p2122 v1 contract and admission review

**Status:** design/admission review only. This document does not implement p2122, activate resource limits, claim a p2122 Native result, or accept Stage 2.

**Project:** PC-BRANCH-CLOJURE-DUTCH  
**Branch baseline reviewed:** Clojure+Nederlands at a501820f78731616792ae86554b27b841813af2d  
**Review date:** 2026-12-04  
**Stage 2:** OPEN; acceptance remains false.

## 1. Evidence basis and scope

The preceding p3332 gate is now complete on the reviewed baseline:

- GitHub Actions run 47277445526: COMPLETED / SUCCESS, attempt 1, head SHA a501820f78731616792ae86554b27b841813af2d.
- Exact branch comparison against that SHA: identical, ahead 0 / behind 0.
- Verify job 144854535852: SUCCESS.
- p3332 pilot job 144854536244: SUCCESS.
- Native Stage-2 discovery24 job 144854536343: SUCCESS; Stage 1 regression reported 165 tests, 272,760 assertions, 0 failures, 0 errors.
- p3332 pilot artifact 15813418720: 12,537 bytes, ZIP SHA-256 b30fef276b45b574126d920ba4a0177b1e77a5adc4f601bb6945fff7bc37b2f4, CRC 3/3.
- p3332 differential artifact 15815256065: 15,672 bytes, ZIP SHA-256 c7fda5b5211a1f234499198d2676fa4169d599028e5772894233a429b808988b, CRC 5/5.
- The p3332 Native result is PASS_CANONICAL_P3332_V1_ONLY. It is not a p2122 run and does not accept Stage 2.

The canonical seven-case source artifact is artifact 14697129391 from run 44877197819, with source head 0cde9a3ec6e5c3ec142ab0e765013545de1e8701. Its ZIP SHA-256 was independently rechecked as d02e29e5b61286d76b946da75bdb19c7b1af5532978e934b5a6400304f0f0a47; CRC test passed and the archive contains one 98,812-byte EDN member. The separate Alternative-B cost audit is recorded in discovery24_budget_contract_v2.md at commit a1357bfada0f0dd80b8f636764d59d00be66d7cc. The original feasibility artifact marks selective-prefix-cell-cost as not measured; the costs below are from the later bounded QA counters, not from that artifact and not from Native telemetry.

## 2. Exact canonical p2122 input identity

This is one exact canonical case, not a rectangular generalization.

| Field | Required value |
|---|---:|
| Case | base-middle |
| Year | 5000 |
| Calculation day | -15055671 |
| Target day | -15055581 |
| Open gate day | -15057703 |
| Close gate day | -15053459 |
| Month count m | 45 |
| Sum of month lengths N | 4244 |
| One-based prefix position p | 2122 |
| Search budget | 128 |
| Rank decimal digits | 6764 |
| Rank bit length | 22469 |
| Root weaving-total decimal digits | 6765 |
| Root weaving-total bit length | 22470 |

Canonical month-length profile, in order:

[115, 108, 119, 109, 106, 81, 115, 114, 117, 120, 98, 52, 81, 97, 121, 97, 115, 96, 107, 61, 106, 115, 119, 39, 84, 103, 115, 107, 55, 119, 97, 50, 122, 110, 81, 54, 101, 83, 88, 40, 25, 77, 98, 122, 105]

Fingerprints are SHA-256 over comma-separated decimal profile values and decimal rank text, respectively:

- Profile: 6d64022344c04935e6423aa6f96b285098d35b9b5ecb4b8c57a4c7149773a134
- Rank: 160ca5c4a8ee5d0ec29c583a0d7ab91a71d8be4b7dc4c139ebaae066596dcff3

These hashes were recomputed from the base-middle case in the verified seven-case artifact. The canonical streamed frame is 6,955 bytes and must be sent as two chunks of 4,096 and 2,859 bytes, retaining the 4,096-byte chunk limit and avoiding full-frame materialization or full weaving.

The canonical prefix witness recorded by the two independent QA decompositions is SHA-256 7d6f42ab49adcad39e8c24405d2e5c2ed01bbd03d4dfe5dcd136cd8916b4b243, with terminal month label 33 and day-in-month 68. This is a two-field prefix witness, not the five-field date result.

## 3. Exact billing and legacy-refusal contract

The two independent suffix-count decompositions (gap convolution and in-place insertion DP) agreed on:

- Full p2122 shared-group charge: 13,056,276.
- Full-prefix SHA-256: 7d6f42ab49adcad39e8c24405d2e5c2ed01bbd03d4dfe5dcd136cd8916b4b243.
- Terminal month/day: 33 / 68.
- QA in-place DP writes: 9,918,997. This is an algorithm-specific QA counter, not a Native measurement.
- Historical first refusal under the unchanged 5,000,000 legacy budget: position 19, requiring 5,061,345.

The two QA counters used the same canonical input and the same billing formula; their independence is in suffix-count decomposition, not in input generation or billing-contract definition. Both completed the three Alternative-B targets with exit 0 and matched full charge, prefix digest, terminal label/day and legacy first refusal. Recorded script SHA-256 values: gap oracle 57c777c6e9dd88e755cefd3fdf21b389fa5065988e36b772ceef75924d86ae45; insertion oracle cb739431e97dac920ced534c7aa1555fc1c0ab0a186b818a57c2c1beb63c1e10. Their source blobs are 60e94fe91acd8d620890650c23d0ce7f4f489e54 and e3a5616acda7c1fd1853e9c6114049efa86d7bd3.

The owner-approved outer planning maximum is 14,000,000. The exact p2122 cap 13,056,276 is below it by 943,724 (6.74%). This does not authorize changing the default or legacy cap. A p2122 implementation must use a separate versioned opt-in, admit exactly 13,056,276, refuse 13,056,275 before emitting any date, and preserve the legacy 5,000,000 refusal at position 19. There must be no fallback between the new opt-in and the legacy route.

## 4. Admission certificate: current limits are insufficient

The current generic admission-certificate function, applied to (m,N,p)=(45,4244,2122), gives:

| Quantity | Certificate |
|---|---:|
| B | 50,962 |
| W = 2B + 2 | 101,926 |
| Q = 1 + (p - 1)m | 95,446 |
| Scalar upper bound | 4,877,235,271,424 |
| Bit-work upper bound | 810,722,473,090,408,357,728,256 |
| Live-payload upper bound (bits) | 1,549,110,142 |

The unchanged legacy limits are 5,000,000 DP writes, 550,000,000,000 scalar primitives, 65,000,000,000,000,000,000,000 bit-work, 1,000,000,000 payload bits, 90 seconds whole-call wall watchdog, and 256 MiB sampled heap delta. p2122 exceeds the legacy scalar, bit, payload and DP-write limits; it cannot run under the legacy contract.

The p3332 pilot's candidate-only ceilings were 5.6e12 scalar, 8.2e23 bit-work, 1.55e9 payload bits and 11,000,000 DP writes. They are not active global limits. Against those planning numbers, p2122 would consume 87.09% of scalar, 98.87% of bit-work, 99.943% of payload and 90.17% of the DP-write allowance. In particular, the bit headroom is only 1.13% and payload headroom only 889,858 bits (0.0574%). Those margins are too narrow to activate the p3332 ceilings for p2122 without a tighter, separately proved p2122 certificate. The 11M DP-write allowance is also only a planning ceiling; the 9,918,997 value is from QA, not a Native run.

The p3332 Native pilot measured 137.790 seconds, 188,067,816 bytes heap delta, 332,403,433 scalar primitives, 22,657,925,438,628 bit-work and 5,947,265 DP writes. A linear estimate using the p2122/p3332 QA DP-write ratio (9,918,997 / 5,947,265 = 1.668) is about 229.8 seconds. This is a planning estimate only, not a p2122 runtime prediction. Therefore p2122 must not inherit the p3332 180-second watchdog or claim its 256 MiB heap result as p2122 evidence.

## 5. Tighter word-bound proof candidate — not yet accepted

The verified canonical artifact records the exact root weaving total as 6,765 decimal digits / 22,470 bits; the canonical rank is no larger and is 22,469 bits. The profile maximum is 122, so the cached binomial-product path has k <= 121. With n <= 4,243, the largest numerator product bound (product of 4,243-121+i for i=1..121) is 1,456 bits; 121! is 668 bits. The tail recurrence's binomial weight has n <= 4,364, so the crude bound 2^4,364 is still below the root total's 22,470-bit width.

This makes W=22,470 a plausible tighter p2122 word-width bound, but it is not yet a proven replacement for W=101,926. Before using it, a separate proof and executable QA must establish that every suffix count, DP cell, partial sum and active-group factor is bounded by the exact root total, and that every numerator/denominator/weight intermediate is covered by the stated smaller bounds. B, chars, bit-work and payload must then be re-derived consistently; do not merely substitute a smaller W into the old formula or activate the resulting numbers by assumption. Until this proof is complete, the current certificate remains authoritative and p2122 Native admission is NOT READY.

## 6. Required p2122 v1 implementation and QA gates

After the tighter certificate proof, the intended narrow implementation is:

1. Add a distinct contract identifier :canonical-p2122-v1 and explicit date-adapter entry point. Do not change the public dispatcher, default route, legacy limits or main/protected branches.
2. Check the calculation-day / target-day / search-budget tuple before date selection. After real production selection, require year 5000, open/close gates -15057703/-15053459, 45 months, 4,244 days and position 2,122.
3. Require the exact profile and rank fingerprints above before rank decoding or expensive DP. The rank must come from the real production selection path; do not inject a fixture rank.
4. Reuse only the existing bounded suffix LRU if justified; do not add a second cache or enlarge the 2,048-entry capacity. If the cached factorial/binomial path is reused, extend its equivalence tests to p2122's n<=4244 and k<=121, including miss/hit/recompute, tagged-key isolation and LRU eviction.
5. Keep the exact group cap 13,056,276, cap-minus-one refusal, and old 5M first refusal. Resource admission must precede rank decoding and DP allocation; resource refusal must perform zero DP writes and emit no date.
6. Preserve streaming, <=4,096-byte chunks, no full-frame allocation, and no full weaving.
7. Generate the independent normative five-field date tuple from the normative oracle on the same exact source SHA. The original seven-case artifact explicitly does not prove the five fields for this interior case; do not infer or copy them from the month/day prefix witness.
8. Test malformed date/profile/rank/position, out-of-scope inputs, exact-cap success, cap-minus-one, legacy refusal, and each resource boundary. Verify that refusal occurs before month-name selection and before any date components are emitted.
9. Run one p2122 Native pilot only after the admission proof is complete. Record the exact source SHA, run/job/log, all counters, whole-call wall and heap telemetry, chunk details, artifact CRC/SHA and independent oracle results. Full Stage 1 regression and exact-SHA verify remain separate gates.
10. Do not run the seven-case suite, merge, change main/protected branches, or publish as part of this p2122 pilot.

## 7. Review decision and next action

**Admission review result: NOT READY for p2122 Native yet.** The canonical billing contract is within the owner-approved 14M outer planning maximum, and its full-prefix result is independently reproduced by two QA decompositions. However, the current generic resource certificate has inadequate headroom under the p3332 candidate ceilings, and no p2122 Native runtime/heap evidence exists. The exact five-field date result is also still unproven.

**NEXT:** prove and implement the p2122-specific tighter word/resource certificate, with an independent checker for the 22,470-bit candidate bound and re-derived B/chars/bit/payload limits. Only after that proof passes should the isolated :canonical-p2122-v1 implementation and one Native pilot be prepared. Stage 2 remains OPEN and unaccepted.
