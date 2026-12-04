# Stage02 Appendix A production-source full differential — QA contract

## Scope and isolation

This gate follows the accepted 70/70 production-quintet integration gate at parent
`0e67293ccd242e34cf6f6485844475c532f62f85`. It adds only two Stage02 source candidates
(`src/stage02_choose_wide.logo`, `src/stage02_choose_rank.logo`) and the QA driver,
independent host oracle, contract, and workflow. The source candidates are present under
`src/` only on the isolated QA branch
`qa/logo-ido-stage2-production-differential-20261204`. The canonical `Logo+Ido` branch
must remain at `ad001c6aeeb6c758f5004b206a656fec5d6fc403`; no main/protected-branch
update, merge, or publication is permitted.

The wide source candidate is a deterministic namespace promotion of the accepted
`qa/logo_choose_wide_limb_candidate_v3.logo` implementation: only the internal helper
namespace changes from `qa.cw.*` to `monster.stage02.choose.wide.*`, and three
QA-specific comments are replaced. The rank source candidate is the accepted rank
dispatcher with its QA-specific header comment replaced. The workflow verifies these
transformations byte-for-byte and locks all pre-existing production source and
normative-reference blobs.

## Input domain and measured work

- One exact sauce context: calculation day `nr.foundation`, target day `nr.foundation + 1`,
  opening/closing/exact values fixed by the accepted production quintet driver.
- Exhaustive valid ASK domain: queried ID 1–6 × seal 0–99 = **600** pairs.
- Full downstream stream checks: queried ID 1–6 × seals
  `0, 1, 11, 12, 20, 21, 98, 99` = **48** complete streams. Each stream checks
  ASK, ANSWER.AT boundaries, CHOOSE.SHORT, CHOOSE.WIDE, and CHOOSE.RANK dispatch.
- Invalid ASK boundaries: IDs 0 and 7; seals -1 and 100.
- Existing sauce and partition assertions are retained.

Frozen Native assertion count: **1,248**:
10 sauce/context + 600 ASK differential + 2 step-direction coverage + 48×13
downstream checks + 4 invalid-input checks + 8 partition checks.

## Independent oracle

The frozen `test/normative_reference.logo` blob remains unchanged. The Native driver
compares every ASK output to `nr.ask`. A separate Python oracle independently reconstructs
the six positive BI bowls and order emitted by Native, decodes canonical base-10000
little-endian digits, and evaluates the Appendix A formula with
`M = 2^127 - 1` and one-based modular normalization. It checks all 600 actual Native
streams, both step directions, exact input coverage, and the 48 downstream case set.

## Resource and acceptance gates

- Pinned UCBLogo 6.2.5 commit `a0215433f07384e4c42fe247525867f11e6f32f7`.
- Virtual-memory cap: 2 GiB; Native wall timeout: 1,200 seconds; no retries.
- Existing independent CHOOSE.RANK host oracle: 4,548 self-test cases, 26 valid cases,
  13 invalid cases, 39 Native vectors / 156 expected checks.
- Accept this QA gate only if Native exit is 0, all 1,248 assertions and terminal markers
  are present, Python verifies 600/600, both step directions occur, all artifact manifest
  hashes verify, and Canonical Names Lock succeeds on the exact commit.

This QA gate is not Stage2 acceptance and does not authorize canonical promotion. Stage2
remains NOT_ACCEPTED until the original Stage2 acceptance gates and the owner's separate
promotion authorization are satisfied.
