# CHOOSE.WIDE QA gate — normalized fast modular reduction

PROJECT_ID: PC-BRANCH-LOGO-IDO
QA_BRANCH: qa/logo-ido-stage2-choose-wide-fastmod-20261204
BASE_QA_HEAD: 5cf8c4021db52f11840c0a1fc28cbc1a43bd3dd6
CANONICAL_HEAD: ad001c6aeeb6c758f5004b206a656fec5d6fc403
STATUS: QA_ONLY_FASTMOD_BASELINE_AND_DEEP_NATIVE_PENDING
PRODUCTION_CHANGED: NO
STAGE2_ACCEPTED: NO

## Contract

Input: stream [canonical BI first in 1..M, step +/-1], canonical BI N >= 1. Output canonical BI rank 1..N, or [] for invalid input. M=2^127-1. The generalized base helper is QA-only (base >=2). The candidate folds the digit stream least-significant first in exact BI, cycling the answer by one without calling D20's bounded ANSWER.AT.

For the first power S=M^k >=N, L=S-S mod N. If W<=L, output 1+(W-1) mod N. If W>L, output 1 on +1 and N on -1. Exact-limit W=L returns N directly, avoiding a redundant second modulo.

## Performance correction

The prior candidate used bi.regmod, whose quotient-digit routine binary-searched all 10,000 base digits (14 comparisons per quotient digit). The deep Native run 47305847830 timed out after 1,200 seconds at v011_k31_plus_exact_limit; exit 124, peak RSS about 33 MiB. It was a performance timeout, not an assertion mismatch or memory failure.

This branch replaces only the QA candidate's modular remainder operation. It normalizes the divisor's top base-10000 digit, estimates each quotient digit from the leading numerator/divisor digits, corrects the estimate by exact BI comparisons, performs long division, and divides the scaled remainder back by the normalization factor. The algorithm is bounded by the operand digit lengths and does not walk the rejection suffix. The exact-limit shortcut avoids the second remainder operation when W=L.

## Independent validation and gates

- Direct fastmod oracle: 200 deterministic edge/random positive BI pairs, including 4,000-bit divisors; 5,000 host self-tests of the normalized algorithm; 101 Native cross-checks against existing bi.regmod for smaller operands. Expected Native: 200 cases / 501 assertions.
- Existing baseline oracle: 1,956 literal-walk cases + 96 analytic real-M cases + 14 malformed cases; expected Native: 2,066 assertions. It is rerun because the candidate source changed.
- Deep oracle: 4,548 finite host self-tests; 37 Native cases across k=5,6,31,32,33,64,65 and width transitions; expected 185 assertions. It is rerun on the optimized candidate.
- Python fixtures are independent of repository code and normative Logo code. The direct fastmod oracle uses Python integer modulo as the expected result.

## Pinned execution and evidence

UCBLogo 6.2.5 exact upstream commit a0215433f07384e4c42fe247525867f11e6f32f7; 2 GiB virtual-memory cap; direct fastmod timeout 600s; baseline timeout 240s; deep-k timeout 1,200s; job timeout 30 minutes. Artifacts must contain source/interpreter SHAs, generated fixtures, host logs, Native logs, exit codes, resource logs and SHA256SUMS. Acceptance requires completed successful runs/jobs on the exact candidate SHA and verified artifact manifests.

A PASS applies only to this isolated candidate and tested width envelope. It does not accept CHOOSE.RANK, UNRANK.NAMES, BC, CUTLET.PARTITION, WEAVE, the calendar quintet, Stage2, Stage3, merge, main or publication. Canonical Logo+Ido remains unchanged at ad001c6aeeb6c758f5004b206a656fec5d6fc403.
