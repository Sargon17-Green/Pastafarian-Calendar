# Stage02 production quintet + E2E differential gate

STATUS: QA_ONLY_NATIVE_PENDING
BASE_QA_HEAD: ba3bd9142a189ece7d020d611c07d6b870f5e7d2
QA_BRANCH: qa/logo-ido-stage2-production-quintet-20261204
CANONICAL_HEAD: ad001c6aeeb6c758f5004b206a656fec5d6fc403
PRODUCTION_CHANGED: NO
STAGE2_ACCEPTED: NO

## Operational quintet contract

The five core Stage02 production primitives are fixed here as:
1. `monster.stage02.sauce(calculationDay, targetDay)`
2. `monster.stage02.ask(sauce, queriedId, seal)`
3. `monster.stage02.answer.at(stream, k)`
4. `monster.stage02.choose.short(stream, N)`
5. `monster.stage02.choose.wide(stream, N)`

The separate `monster.stage02.choose.rank(stream, N)` dispatcher is tested as an additional integration wrapper; it must dispatch exactly to SHORT for N <= M and WIDE for N > M.

## Inputs and independent oracle

- The Native driver starts from the frozen normative `nr.foundation` and `nr.sauce` at the Stage02 year-5000 anchor.
- Candidate sauce/context/ASK/cutlet-partition overlays are the previously locked QA candidates from the accepted real-sauce, ASK21, and adjacent-ASK work.
- The independent oracle is the exact frozen `test/normative_reference.logo` blob 1c6665771bcb1b1ebec5ee0be0b861bb1c3cf376; it supplies `nr.sauce`, `nr.ask`, `nr.answer.at`, `nr.choose.short`, `nr.choose.wide`, and `nr.choose.rank`.
- The independent Python CHOOSE.RANK oracle is also run first: 4,548 self-tests and 39 cases, with its exact v3 dependency lock.

## Bounded Native matrix

Four end-to-end streams are exercised in one UCBLogo process:
- ASK(2,20): real-sauce path
- ASK(2,21): cutlet-partition path
- ASK(1,11): adjacent path
- ASK(1,12): adjacent path

For each stream, 13 assertions check ASK equality; ANSWER.AT at k=0,1,31 and rejection at k=-1,32; CHOOSE.SHORT at N=1 and N=M; CHOOSE.WIDE at N=M+1; CHOOSE.RANK at N=1,M,M+1; and rejection of N=0. The real-sauce context contributes 18 additional checks, for exactly 70 Native assertions.

## Limits and acceptance

- UCBLogo 6.2.5 pinned to commit a0215433f07384e4c42fe247525867f11e6f32f7.
- One Native process; 1,200-second timeout; 2-GiB virtual-memory cap; no retries.
- Accept this QA gate only when host oracle PASS, Native exit=0, all four UP_STREAM markers appear, UP_SAUCE, all four UP_STREAM markers, UP_PRODUCTION_QUINTET 5, UP_RANK_DISPATCH 1, UP_NATIVE_CHECKS 70, UP_NATIVE_PASIS, and the uploaded artifact SHA/CRC/manifest are independently verified.
- This gate does not change canonical source, main, protected branches, release or publication. Stage2 remains NOT ACCEPTED until all original acceptance gates and the separate full end-to-end differential are accepted.
