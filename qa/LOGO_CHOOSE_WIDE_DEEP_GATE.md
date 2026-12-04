# PC-BRANCH-LOGO-IDO — CHOOSE.WIDE optimized deep-k Native QA

PROJECT_ID: PC-BRANCH-LOGO-IDO
QA_BRANCH: qa/logo-ido-stage2-choose-wide-fastmod-20261204
BASE_QA_HEAD: 5cf8c4021db52f11840c0a1fc28cbc1a43bd3dd6
CANONICAL_HEAD: ad001c6aeeb6c758f5004b206a656fec5d6fc403
STATUS: FASTMOD_NATIVE_PENDING
PRODUCTION_CHANGED: NO
STAGE2_ACCEPTED: NO

## Prior failure adjudication

The previous candidate SHA 5cf8c4021db52f11840c0a1fc28cbc1a43bd3dd6 passed its original 2,066-case baseline gate but the deep-k Native run 47305847830 did not complete. It timed out at 1,200 seconds (exit 124) while processing v011_k31_plus_exact_limit; 11/37 cases had started, peak RSS was about 33 MiB, and there was no OOM or reported assertion failure. The artifact archive SHA256 matched the run log, ZIP CRC passed, and all 9/9 manifest entries matched. This is a performance failure, not a correctness PASS and not evidence of incorrect output.

## Optimized candidate

This branch uses a QA-only normalized base-10000 modular remainder implementation in qa/logo_choose_wide_candidate.logo. It scales numerator and divisor so the divisor's leading limb is at least 5,000, estimates each quotient limb from the leading limbs, adjusts by exact comparisons, runs digitwise division, then divides the scaled remainder by the normalization factor. A 5,000-case Python host self-test validates the same mathematical reduction against Python %. A separate Native fixture directly checks 200 BI pairs, including 4,000-bit divisors, and cross-checks 101 smaller pairs against the existing bi.regmod. The exact-limit W=L branch returns N without computing a second remainder.

## Deep mathematical contract

M=2^127-1. For positive canonical BI N, k is the least positive integer with S=M^k>=N. For stream [first,step], first in [1,M], step exactly +/-1:
W=1+sum((x_j-1)*M^j), where x_j=1+((first-1+j*step) mod M).
L=floor(S/N)*N=S-(S mod N).
Required rank: if W<=L, 1+((W-1) mod N); if W>L and step=+1, 1; if W>L and step=-1, N.

The candidate does not enumerate rejected suffixes. The deep oracle constructs digit streams explicitly and cross-checks an independent closed-form construction. A finite literal walker checks 4,548 small-domain cases.

## Coverage and Native gates

- Direct fastmod: 200 cases, 501 assertions, 101 comparisons against existing bi.regmod for smaller operands.
- Baseline CHOOSE.WIDE: 2,066 assertions (1956 literal-walk, 96 analytic real-M, 14 malformed).
- Deep-k: 37 cases, 185 assertions at k=5,6,31,32,33,64,65 and width transitions.
- The host oracle reports 14 long-rejection cases, the largest skipped-walk diagnostic being 8,254 bits; this is not a Native iteration.

## Execution

UCBLogo 6.2.5 pinned at a0215433f07384e4c42fe247525867f11e6f32f7. Direct fastmod timeout 600s; baseline 240s; deep 1,200s; 2 GiB virtual-memory cap; GitHub job timeout 30 minutes. Artifacts include exact source/interpreter SHA, fixtures, host/native logs, exit codes, resource logs and manifest.

A PASS applies only to this QA candidate and exact tested SHA. It does not promote any other Appendix A component or accept Stage2. No canonical source, protected branch, merge, release or publication is changed.
