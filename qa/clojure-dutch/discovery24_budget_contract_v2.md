# DISCOVERY24 — staged budget contract v2 (owner-approved design, not acceptance)

Project PC-BRANCH-CLOJURE-DUTCH. Owner authorized alternative B on 2026-11-30: calculate full costs, redesign bounded contract, pursue original seven canonical E2E cases. Baseline f5450e5474049f44b7f482fd30dd096c137cb358. Stage 2 OPEN. No production changes in this document.

## Exact QA evidence
Original artifact 14697129391, run 44877197819, verified ZIP SHA256 d02e29e5b61286d76b946da75bdb19c7b1af5532978e934b5a6400304f0f0a47. Extracted seven flat canonical case maps from discovery24_generic_feasibility.edn; checked root exact rank total against recorded total, and rank within total. Two Python QA counters, based on existing same-branch exact gap-convolution and in-place insertion decompositions (source blobs 60e94fe91acd8d620890650c23d0ce7f4f489e54 and e3a5616acda7c1fd1853e9c6114049efa86d7bd3), independently count suffix blocks, follow lexicographic ranks and sum original group charges. Both use the same canonical input and billing formula, so independence is of suffix counting, not input or contract. Root first label is free; active group charge 1+(m-opened)*remaining, new group charge 1+(m-opened-1)*remaining only if examined. No substitution of DP writes for billed units.

| target | m/N | full billed | old first refusal position / required | prefix SHA256 | label/day | QA DP writes |
|---|---|---:|---|---|---|---:|
| p520 | 33/3569 | 5218257 | 82 / 5002652 | 65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b | 10/18 | 3713186 |
| p2122 | 45/4244 | 13056276 | 19 / 5061345 | 7d6f42ab49adcad39e8c24405d2e5c2ed01bbd03d4dfe5dcd136cd8916b4b243 | 33/68 | 9918997 |
| p3332 | 41/3700 | 8579804 | 28 / 5020237 | 1ac0ecade1ffc8a722df5307ecf4836bd3a511db60aca4678035c31148d02d37 | 17/110 | 6018028 |

Both counters completed all three targets with exit 0; full billed, prefix digest, label/day and first refusal match. Local bounded Python processes: address space 768 MiB, CPU soft/hard 85/90 s, external 105 s timeout, independent per case, cache sizes 1024/1800. Gap runtime p520 11.062 s, p2122 34.067 s, p3332 22.597 s; insertion 12.094/34.701/22.961 s respectively. QA DP writes are implementation/cache-specific, not Native measurements. Local QA script SHA256 gap 57c777c6e9dd88e755cefd3fdf21b389fa5065988e36b772ceef75924d86ae45; insertion cb739431e97dac920ced534c7aa1555fc1c0ab0a186b818a57c2c1beb63c1e10. Neither Native nor production date API was run in this audit. Historical p520 modeled five fields [5000,7,17,27,18], not production-date PASS.

## Staged bounded contract
Preserve original default contract (5,000,000, legacy refusal semantics) and all historical evidence. Explicit versioned opt-in, no fallback, no public dispatcher change until acceptance. Design outer group-charge cap 14,000,000, sufficient for these three canonical inputs only; exact per-case QA caps above and minus-one refusal mandatory. Do not claim universal coverage of the rectangular domain. Canonical suite includes first/last fast paths at m<=46, N<=5567; new interior contract initially whitelists only canonical profile/rank/position combinations, then generalize only after explicit admission proof. Independent normative five-field oracle required, not just prefix equality. Exact source and canonical fingerprints must be checked before work. Negative malformed rank/profile, out-of-scope input, budget-minus-one, old 5M refusal, and resource refusal must fail closed without emitting a date. No full-frame allocation or weaving.

Analytical certificate at baseline src/pastafari/alternatieve_prefix.clj blob 61156ad10c41c21a17df5841c8b7d8307b398ae4:
| p | scalar | bit | payload bits |
|---|---:|---:|---:|
| 520 | 548176392704 | 64451838941170797954816 | 987726308 |
| 2122 | 4877235271424 | 810722473090408357728256 | 1549110142 |
| 3332 | 5566966253824 | 703427984782694736170240 | 1311791198 |

Existing admission caps 550000000000 scalar, 65000000000000000000000 bit, 1000000000 payload bits, DP writes 5000000; p520 fits these analytical caps, other two do not. Candidate planning ceilings for later pilots only: 5.6e12 scalar, 8.2e23 bit, 1.55e9 payload bits and 11M QA-derived DP writes. These are NOT active limits and do not prove safe execution: tighten certificate and/or implement bounded optimizations if needed. Retain measured 90s whole-call watchdog and 256 MiB sampled heap delta for first pilot, independent process hard timeout and JVM heap cap; no silent weakening or reset of watchdog. For later categories, measure bounded performance and derive justified limits; if failed, diagnose rather than repeatedly raise caps. Check limits before allocation/work where possible; record exact counters and telemetry with SHA, job, artifact and checksums.

Order: (1) p520 production opt-in only, exact group cap 5218257 and cap-minus-one/legacy refusal, same admission/DP/physical limits; compare five fields with independently derived normative result. (2) p3332, after p520 accepted in its narrow scope; design admission/write limit and test only one expensive category per push. (3) p2122, same approach. (4) seven exact canonical real E2E cases, including four boundary fast paths under exact current source, Stage 1 regression, original Stage 2 acceptance gates. One expensive category per push. No generic PASS from partial results; no merge/main/publication. No manual duplicate dispatch. Current next action is p520 implementation and QA on branch; other limits are planning numbers.
