# PC-BRANCH-LOGO-IDO — CHOOSE.WIDE deep-k Native QA gate

PROJECT_ID: PC-BRANCH-LOGO-IDO
QA_BRANCH: qa/logo-ido-stage2-choose-wide-20261204
BASE_QA_HEAD: 0529927bf55ea57fd80067e52eeb9a1814da674b
CANONICAL_HEAD: ad001c6aeeb6c758f5004b206a656fec5d6fc403
STATUS: QA_ONLY_DEEP_K_NATIVE_GATE
PRODUCTION_CHANGED: NO
STAGE2_ACCEPTED: NO
LAST_COMPLETED_STAGE: 1

## Purpose and scope

This gate extends the current isolated CHOOSE.WIDE candidate beyond its existing k<=4 Native fixture. It tests the exact same QA candidate and exact-BI dependencies at k=5,6,31,32,33,64,65, plus the 31/32, 32/33 and 64/65 width transitions. It does not alter canonical production source or accept Stage 2.

The current QA candidate is qa/logo_choose_wide_candidate.logo, Git blob 681c47f70c4fbc9059c8c4d42f8fb8f4073f6196. Its earlier exact-SHA run 47273726899 passed 2,066 Native cases at SHA 0529927bf55ea57fd80067e52eeb9a1814da674b. This new gate adds deep-k evidence; it does not replace or broaden that prior result retroactively.

## Frozen mathematical contract

M = 2^127 - 1, represented with the repository exact-BI library in base 10000.

For positive canonical BI N, k is the least positive integer with S=M^k >= N. For the cyclic stream [first, step], first is a canonical BI in [1,M], step is exactly +1 or -1, and x_j = 1 + ((first-1 + j*step) mod M).

W = 1 + sum((x_j - 1) * M^j), for j=0..k-1.
L = floor(S/N) * N = S - (S mod N).

The required rank is:
- if W <= L: 1 + ((W-1) mod N);
- if W > L and step=+1: 1;
- if W > L and step=-1: N.

The rejected suffix is not enumerated by the candidate. The two rejection results follow from the first accepted point on the cyclic interval [1,S]: a +1 walk wraps to 1; a -1 walk reaches L, whose rank is N because L is a multiple of N.

## Independent oracle and deterministic coverage

Generator: qa/logo_choose_wide_deep_oracle.py. It imports no project code and reads no normative Logo reference. It constructs the digit stream by explicit cyclic stepping and high-to-low Horner assembly. A second closed-form digit construction is cross-checked against it. A finite literal walker exhaustively checks the constant-time suffix result for 4,548 small-domain cases (bases 2..6, widths 1..3).

The exact-M fixture contains 37 valid cases:
- 28 cases across k=5,6,31,32,33,64,65: both step directions with a long rejected suffix, and both directions at the exact W=L boundary.
- 9 width-transition cases at N=M^31-1, M^31, M^31+1; N=M^32-1, M^32, M^32+1; and N=M^64-1, M^64, M^64+1.
- 14 long-rejection cases have a skipped walk length exceeding 2^100; the largest has 8,254 bits. This is an oracle-derived diagnostic, not an iteration performed by Native.
- Native requires 37 cases and 185 assertions: canonical BI output, exact Python-integer expected value, lower/upper rank bounds, and repeatability.

## Pinned execution and evidence

- UCBLogo 6.2.5 exact upstream commit: a0215433f07384e4c42fe247525867f11e6f32f7.
- Native timeout: 1,200 seconds; GitHub job timeout: 30 minutes.
- Virtual-memory cap: 2 GiB.
- Exact source locks cover src/exact_integer.logo, src/stage02_context.logo, src/stage02_answer_at.logo, the QA candidate, this generator and this gate document.
- The artifact must contain source SHA, interpreter SHA, source SHA-256 list, generated fixture, host log, Native log, exit code, resource log and SHA256SUMS.
- Acceptance of this gate requires completed/success run and job, exact head SHA, all exact Native markers, exit code 0, verified artifact download and all manifest hashes.

## Interpretation and non-promotion

A PASS applies only to this QA candidate at the exact tested SHA and widths. It does not prove unbounded k, production integration, CHOOSE.RANK dispatch, the calendar quintet, Stage 2 acceptance, Stage 3, merge, main or publication.

Historical QA Native runs at SHA 633db2c4c12e7d4ba0872b2c97fdf23439e1bea7 exercised a different general-wide candidate at k=4,5,6,32,33,64. Those results are useful historical evidence but are not transferable to this candidate. Canonical Logo+Ido remains ad001c6aeeb6c758f5004b206a656fec5d6fc403 and is not modified by this gate.
