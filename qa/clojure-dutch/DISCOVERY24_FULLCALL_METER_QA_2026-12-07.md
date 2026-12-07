# DISCOVERY24 full-call meter — QA-only evidence

Date: 2026-12-07  
Project: `PC-BRANCH-CLOJURE-DUTCH`  
Canonical source SHA: `f7bdac4b655942e05a240c2f3277403f0862e675`  
QA branch base before this evidence commit: `3845630bfd924cfa883f11a71c7c53b0d97e6e8d`

## Fixed artifacts

- Evidence ZIP SHA-256: `a71a1a251b77d8311f14b0f3c0c1940fb94f34c6c9f40e7ccb0063f096f9927a`
- Readable QA script SHA-256: `16ae3bb40fc61d5249051f66de11d866dc6a791f58e4baf65962e13cc2f889c2`
- Result JSON SHA-256: `73e9114ce2900b91f2dffadb6fdf03fdb3ead6323ac507fc8d97f89434440223`
- The ZIP contains the readable script, compressed copy, result/meta JSON, exact-cap and one-under logs, timing logs, and this QA report.

## Local execution evidence

- Candidate full-call research meter: `2,684,445,941` units.
- Exact-cap full call: PASS at `2,684,445,941`.
- Cap-minus-one full call: REFUSED before output-object work; `spent=2,684,441,845`, `next=4,096`, `proposed=2,684,445,941`.
- Zero-cap and negative-cap refusal: PASS.
- Tiny exhaustive: 584 exact cases; 368 low-precision ambiguous cases failed closed, with no numeric witness.
- Sticky-ceiling checks: 512; scaled comparisons: 6,400.
- Exact dense oracle and independent forward-insertion oracle agreed on root, checkpoint residuals/suffixes, and p81/p82/p520 prefix hashes.
- Prefix hashes: p81 `2d44e8c3ba6770c498098be3a463df3941d1079ee8c0bfbdd9c2010b87be8e1a`; p82 `3408b680fac534e4c34ef0d123b6f09e05314be31210d82f14d2a61e84d8c219`; p520 `65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b`.
- Legacy 5,000,000 raming unchanged; first refusal remains p82 at `5,002,652` after p81 `4,995,675`.
- Parent process: 58.486 s, peak RSS 189,816 KiB. Exact-cap child: 13.799 s / 187,276 KiB. One-under child: 13.164 s / 187,292 KiB.
- Local process limits: 512 MiB address-space limit, 90 s CPU limit per process, 140 s outer wall timeout.
- No CI or Native run was dispatched in this turn. No production code changed.

## Gate status and limitation

The `2,684,445,941` value is a QA research-meter unit total. It combines 64-bit-word arithmetic charges with compact interval/sticky, parse, control, state, and output charges. It is **not** the approved Alternative C scalar `S`, bit-work `T`, logical live-payload `L`, nor the legacy raming. The cumulative retained-bits counter is not a simultaneous-live-payload measurement and cannot be substituted for `L`.

The approved caps remain `S ≤ 550,000,000,000`, `T ≤ 65,000,000,000,000,000,000,000`, `L ≤ 1,000,000,000` bits, and DP writes `≤ 5,000,000`. This run does not yet reconcile the additional parser/sticky/conversion/retained-query/output work with those approved metrics.

**Therefore production admission is NOT ESTABLISHED and Stage2 remains NOT_ACCEPTED.** The exact-cap and one-under PASS/REFUSAL apply only to this research meter, not to the approved production admission caps.

## NEXT

Derive a phase-aware mapping of compact-interval arithmetic, JSON parsing, sticky comparisons, conversions, retained query state, and output work into the approved `S/T/L/DP-write` ledger. Establish an analytical peak live-payload upper bound across the sequential compact and exact-adjoint phases; then test exact-boundary and cap-minus-one refusal against those approved metrics. Keep the legacy 5,000,000 raming unchanged. Do not integrate production or accept Stage2 before that gate passes.
