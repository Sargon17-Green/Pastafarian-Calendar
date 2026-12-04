# PC-BRANCH-LOGO-IDO — UNRANK.NAMES isolated Native QA gate

PROJECT_ID: PC-BRANCH-LOGO-IDO
QA_BRANCH: qa/logo-ido-stage2-unrank-names-20261204
BASE_QA_HEAD: 4d6816c35c8223ced5ca03a8530a6a692eb98a37
CANONICAL_HEAD: ad001c6aeeb6c758f5004b206a656fec5d6fc403
STATUS: QA_ONLY_UNRANK_NAMES_NATIVE_PENDING
PRODUCTION_CHANGED: NO
STAGE2_ACCEPTED: NO

## Normative contract

Frozen reference: test/normative_reference.logo, blob 625171ecd5fd93fb8381686f2b2f6b29ed3649cf. The relevant definitions are nr.falling (lines 437–440) and nr.unrank.names / nr.unrank.names.work (lines 442–453).

For masterCount n, 0 <= k <= n, and 1-based rank r in [1, P(n,k)] where P(n,k)=n!/(n-k)!:
- return the r-th lexicographic ordered k-permutation of [1..n];
- P(n,k) is the falling factorial n*(n-1)*...*(n-k+1);
- at each position, block=P(remainingCount-1,left-1), q=floor((r-1)/block), chosen=remaining[q], and next rank=1+((r-1) mod block);
- k=0 has exactly one result, the empty list, at rank 1;
- malformed inputs and ranks outside the domain return the empty list in this QA contract.

The new Logo implementation is written independently from the normative procedure structure. It does not import or copy the candidate or fixtures from the earlier names QA branch.

## Independent oracle and coverage

Generator: qa/logo_unrank_names_oracle.py. It uses Python math.perm, lexicographic available-item selection, and a separate inverse rank function. It does not import repository code or use a previous QA fixture.

- 414 exhaustive cases: every rank for every k=0..n and n=1..5.
- 107 larger boundary cases: (17,6), (17,17), (47,8), (47,17), (47,47); for (47,8), all 94 first-choice block boundaries plus the midpoint.
- 10 malformed/out-of-range cases: n/k bounds, zero/too-large rank, fractional n/k, noncanonical rank and non-BI rank.
- Total: 521 valid + 10 invalid = 531 Native cases.
- Valid cases require 5 assertions: output length, distinct/in-range elements, exact independent expected list, exact falling factorial, and repeatability. Invalid cases require rejection and repeatability. Total Native expectation: 2,625 assertions.

## Pinned execution and evidence

- UCBLogo 6.2.5 exact upstream commit: a0215433f07384e4c42fe247525867f11e6f32f7.
- Native timeout: 1,200 seconds; GitHub job timeout: 30 minutes.
- Virtual-memory cap: 2 GiB.
- Source locks cover src/exact_integer.logo, src/stage02_context.logo, this candidate, the oracle and this gate document.
- Artifact must contain source SHA, interpreter SHA, source SHA-256 list, generated fixture, host log, Native log, exit code, resource log and SHA256SUMS.
- Acceptance requires completed successful run/job, exact head SHA, all Native markers, exit code 0, artifact download and verified manifest hashes.

## Non-promotion

A PASS applies only to this isolated UNRANK.NAMES candidate. It does not accept CHOOSE.RANK, CHOOSE.WIDE, the other Appendix A primitives, the calendar-date quintet, Stage2, Stage3, merge, main or publication. The canonical Logo+Ido HEAD remains ad001c6aeeb6c758f5004b206a656fec5d6fc403 and is not modified.
