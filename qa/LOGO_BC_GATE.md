# PC-BRANCH-LOGO-IDO — bounded compositions (BC) isolated Native QA gate

PROJECT_ID: PC-BRANCH-LOGO-IDO
QA_BRANCH: qa/logo-ido-stage2-bounded-compositions-20261204
BASE_QA_HEAD: 0c3b0df38271402d3b5617a943f5120b1c38fc06
CANONICAL_HEAD: ad001c6aeeb6c758f5004b206a656fec5d6fc403
STATUS: QA_ONLY_BC_NATIVE_PENDING
PRODUCTION_CHANGED: NO
STAGE2_ACCEPTED: NO

## Normative contract and calendar domain

Frozen reference: test/normative_reference.logo, blob 625171ecd5fd93fb8381686f2b2f6b29ed3649cf. The normative functions are nr.bc.reset, nr.bc.count, nr.bc.unrank and nr.bc.unrank.work (approximately lines 455–509). The month-length selector calls BC with total L, monthCount, minimum 4 and maximum 123 (nr.choose.month.lengths, lines 898–904).

For integer total T, slot count k, and bounds lo..hi:
- count the ordered vectors x[1..k] with each lo <= x[i] <= hi and sum(x)=T;
- return the exact count as canonical BI;
- unrank is 1-based lexicographic order, where each candidate first value x owns a block of count(T-x,k-1,lo,hi);
- invalid parameters or an out-of-range rank produce BI zero for count and [] for unrank.

The QA implementation uses a local indexed UCBLogo array cache, not a persistent global memo table. Cache index is slots*(topLevelTotal+1)+remainingTotal+1. The QA-only session reporter shares one local cache across a batch of unrank ranks; it is a test helper, not a public Appendix A API.

## Independent oracle and coverage

Candidate: qa/logo_bc_candidate.logo. Generator: qa/logo_bc_oracle.py. No source or fixture is copied from another QA branch.

The Python oracle uses top-down DP for exact counts and lexicographic unranking. It independently cross-checks counts against inclusion-exclusion and brute-force enumeration for all small domains, and round-trips every sampled vector through a separate lexicographic rank function.

- 250 small valid domains: slots 0..4, lo 0..2, hi lo..4, all feasible totals.
- 7 calendar-scale domains, including (365,47,4,123), (366,47,4,123), (365,47,7,8), (366,47,7,8), and month-count boundary examples.
- 554 valid unrank ranks across the domains, including first, middle, last and selected first-value block boundaries.
- 8 invalid parameter cases, 3 valid-parameter zero-count domains, and one valid-domain rank-overflow case.
- Native expectation: 269 cases and 1,838 assertions.

## Pinned execution and evidence

- UCBLogo 6.2.5 exact upstream commit: a0215433f07384e4c42fe247525867f11e6f32f7.
- Native timeout: 1,200 seconds; GitHub job timeout: 30 minutes.
- Virtual-memory cap: 2 GiB.
- Source locks cover src/exact_integer.logo, src/stage02_context.logo, this candidate, the oracle and this gate document.
- Artifact must contain source SHA, interpreter SHA, source SHA-256 list, generated fixture, host log, Native log, exit code, resource log and SHA256SUMS.
- Acceptance requires completed successful run/job, exact head SHA, all Native markers, exit code 0, artifact download and verified manifest hashes.

## Evidence separation and non-promotion

The earlier D20-D21 composition run 44928238825 tests answer.at/choose.short composition, not nr.bc; it is not used as BC evidence. The prior names and cutlet-partition QA branches are also not copied or treated as BC evidence.

A PASS applies only to this isolated BC candidate. It does not accept UNRANK.NAMES, CHOOSE.RANK, CHOOSE.WIDE, CUTLET.PARTITION, WEAVE, the five-field calendar date output, Stage2, Stage3, merge, main or publication. Canonical Logo+Ido remains at ad001c6aeeb6c758f5004b206a656fec5d6fc403 and is not modified.
