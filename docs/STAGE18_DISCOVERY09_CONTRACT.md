# Stage 18 — DISCOVERY09

State at implementation: IMPLEMENTED_CI_PENDING. This document is the measured contract for Stage 18 only.

## Purpose and scope

Stage 18 adds one deliberately incorrect legacy interpretation after the accepted Stage 17 PATCH08 normalization. It does not modify or repair PATCH08, the historical zero-based unranker, any prior stage, or the canonical source-language catalog.

The selected legacy defect is a reverse-lexicographic rank interpretation: the legacy layer treats a canonical zero-based rank as a distance from the final permutation rather than from the first permutation.

## Input

For each of the four accepted Stage 15/17 day pairs, the route begins at makePatch08Context and consumes the visible drop, the one-based order number, and the valid zero-based rank0 produced by PATCH08. The rank0 domain is 0..719.

The four day pairs remain the same branch-local fixtures already accepted in Stage 15 and Stage 17. No fixture or artifact from another language branch is used.

## Legacy behavior introduced

The new adapter computes:

- reverseRank0 = 719 - rank0;
- order = oldPermutationUnrank0(reverseRank0).

This is a valid in-domain lookup for every valid rank0, but it is not the normative lexicographic order for the original rank0. It is intentionally not corrected in Stage 18.

## Production route and output

The route is:

makeDiscovery09Context → Discovery09Dispatcher → legacyReverseLexicographicOrder → oldPermutationUnrank0.

The context records inputRank0, reverseRank0, hasOrder, outOfRange and the six-ID order. It stops at stoppedAtDiscovery09Boundary with status discovery09Only. It adds one trace entry and two metrics; all earlier state remains unchanged.

## Measurable expected-red contract

For the four fixed date pairs:

1. The visible drop must independently recompute to the same value as the Native output.
2. PATCH08 oneBased and rank0 must remain unchanged.
3. reverseRank0 must equal 719-rank0 and remain within 0..719.
4. The returned order must be a valid permutation of IDs 1..6.
5. All 4/4 observed orders must differ from the normative lexicographic order for rank0.
6. The independent Python oracle must independently recompute the visible drops, normalized ranks, reverse ranks and factoradic permutations, and compare every record.
7. Boundary controls must prove 0→719 and 719→0, with valid endpoint permutations.
8. Stage 1–17 regressions must pass on the exact source HEAD. Stage 16 remains its previously accepted expected-red, not a production PASS.
9. Native must exit 1 with the explicit Stage18 expected-red marker; the bounded runner must exit 0. Compiler, source HEAD/tree, canonical lock, ZIP CRC and manifest must be retained and verified.

## Resource limits

- Chapel compiler: 2.10.0.
- Compile timeout: 240 seconds.
- Native timeout: 60 seconds.
- Virtual-memory cap: 4 GiB.
- Native worker threads per locale: 2.

## Acceptance and next stage

Stage 18 is accepted only when the exact-head regression, Native expected-red, independent Python differential, canonical names lock and retained evidence all pass. Stage 19 PATCH09 may begin only after this acceptance. No main, merge or release is authorized by this contract.
