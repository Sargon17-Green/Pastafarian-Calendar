# PC-BRANCH-LOGO-IDO — CHOOSE.RANK isolated Native QA gate

PROJECT_ID: PC-BRANCH-LOGO-IDO
QA_BRANCH: qa/logo-ido-stage2-choose-rank-v3-20261204
BASE_QA_HEAD: db87ae561831748d531833acd46dbf712adcbeac
CANONICAL_HEAD: ad001c6aeeb6c758f5004b206a656fec5d6fc403
STATUS: QA_ONLY_DISPATCH_NATIVE_PENDING_V3_WIDE
PRODUCTION_CHANGED: NO
STAGE2_ACCEPTED: NO

## Normative dispatch contract

The frozen normative reference is test/normative_reference.logo, blob 625171ecd5fd93fb8381686f2b2f6b29ed3649cf. Its nr.choose.rank procedure dispatches to nr.choose.short when N <= M and to nr.choose.wide otherwise (lines 432–434). This candidate follows that two-way dispatch. It deliberately does not copy the three-way wide.general split from an older QA branch: the current CHOOSE.WIDE candidate is a general-k implementation, and the normative dispatcher has no third branch.

For canonical positive BI N:
- if N <= M, call monster.stage02.choose.short;
- if N > M, call monster.stage02.choose.wide;
- reject noncanonical or nonpositive N with the empty list;
- delegate stream validation to the selected reporter;
- do not mutate global state.

The short dependency is the exact canonical blob a556145f52a6c59018b0ef216d7a4fc6813e0f23. The wide dependency is the isolated CHOOSE.WIDE limb v3 candidate blob 34a952db7f3bb70a8258f37aee5bf97fc82a575e (`qa/logo_choose_wide_limb_candidate_v3.logo`). Its separate combined deep Native gate passed at run 47412013940 / job 145317731533 on candidate base SHA 77537eb1c0afd6152b4531db824f4f4e9a2a6819: 37/37 cases and 185/185 assertions. Artifact 15882083110 SHA-256 d702e65332a6036d100b7a1ef7ef9e0d1992a6c13b80cc717f8f2526809156e5 was independently downloaded; ZIP CRC and all 54 manifest entries verified. This CHOOSE.RANK gate remains separate and does not itself accept Stage2 or production code.

## Independent oracle and Native matrix

Generator: qa/logo_choose_rank_oracle.py. It imports no project code and reads no normative Logo reference. The host oracle independently enumerates the cyclic digit stream, assembles W high-to-low, and uses a direct exact-integer cutoff formula. A literal rejection walker validates that formula exhaustively over 4,548 small-domain cases (bases 2..6, widths 1..3).

Native valid cases: 26.
- 22 integer-step cases across N = 1, M-1, M, M+1, M^2-1, M^2, M^2+1, M^31+1, M^32+1, M^64, M^64+1, each with both step directions.
- 4 numeric-float equivalence cases: +1.0 and -1.0 on both N=M (short) and N=M+1 (wide). UCBLogo 6.2.5 compares numeric nodes by value, so 1.0 is numerically equal to 1; 1.5 is not.

Native invalid cases: 13, including malformed stream shapes, first-value bounds, N=0/negative/noncanonical/non-BI, invalid steps 0 and 2, and fractional 1.5 on both the short and wide paths.

Native acceptance requires exactly 39 cases and 156 assertions: canonical BI output, exact independent expected value, lower and upper bounds, and repeatability for valid cases; rejection and repeatability for invalid cases.

## Pinned execution and evidence

- UCBLogo 6.2.5 exact upstream commit: a0215433f07384e4c42fe247525867f11e6f32f7.
- Native timeout: 1,200 seconds; GitHub job timeout: 30 minutes.
- Virtual-memory cap: 2 GiB.
- CHOOSE.WIDE v3 deep prerequisite: run 47412013940, job 145317731533, exact candidate base 77537eb1c0afd6152b4531db824f4f4e9a2a6819; 37/37 Native cases, 185/185 assertions; artifact 15882083110 independently verified.
- Source locks cover src/exact_integer.logo, src/stage02_context.logo, src/stage02_choose_short.logo, the QA CHOOSE.WIDE limb v3 candidate, this rank candidate, the oracle and this gate document.
- The artifact must contain source SHA, interpreter SHA, source SHA-256 list, generated fixture, host log, Native log, exit code, resource log and SHA256SUMS.
- Acceptance of this gate requires a completed successful run and job, exact head SHA, all exact Native markers, exit code 0, artifact download and verified manifest hashes.

## Non-promotion

A PASS applies only to this QA dispatcher at its exact tested SHA. It does not accept the D21 short dependency, CHOOSE.WIDE, the remaining Appendix A primitives, the calendar quintet, Stage 2, Stage 3, merge, main or publication. Canonical Logo+Ido remains at ad001c6aeeb6c758f5004b206a656fec5d6fc403 and is not modified.
