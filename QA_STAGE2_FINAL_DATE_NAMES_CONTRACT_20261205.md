# Stage2 QA contract — ordered distinct catalog-name rank/unrank

Project: PC-BRANCH-LOGO-IDO
Branch: qa/logo-ido-stage2-final-date-audit-20261205
Parent: c786b65da541c4ebf4e103d3d2fc6a119ede3a85
Scope: isolated QA only. No production source, protected branch, merge, release, or Stage2 acceptance. The QA branch already contains the frozen normative-reference update at c786b65; this gate preserves that oracle unchanged while requiring all production src blobs to remain identical to canonical ad001c6.

## Mathematical contract

For catalog size n and sequence length k, with 1 <= k <= n <= 47:

- The domain is an ordered sequence of k distinct integer IDs from 1 through n.
- Ordering is ordinary lexicographic ordering over the ID sequence.
- The exact number of sequences is P(n,k) = n!/(n-k)!.
- rank is one-based and returns the lexicographic position as canonical arbitrary-precision BI.
- unrank maps each canonical BI rank in [1,P(n,k)] to exactly one ordered sequence.
- rank(unrank(r)) = r and unrank(rank(s)) = s.
- Invalid domains, duplicate/out-of-range/non-integer IDs, malformed/noncanonical BI, and ranks outside [1,P(n,k)] return [].
- The implementation may convert only the bounded factoradic digit (0..46) to a Logo small integer. Counts, block sizes, ranks, quotients, and remainders remain BI.

## Production-pipeline integration

Use one real sauce context from qa.up.sauce nr.foundation nr.foundation, and independently construct its normative counterpart with nr.sauce.

- ASK(ctx,5,22) is ranked over the 17-entry cutlet catalog with k=5. Expected total: P(17,5)=742560.
- ASK(ctx,5,33) is ranked over the 47-entry month catalog with k=5. Expected total: P(47,5)=184072680.
- For each stream, compare the candidate ASK output and D21 monster.stage02.choose.short rank against the frozen normative nr.ask and nr.choose.rank; then compare candidate unrank against normative nr.unrank.names.
- Map the resulting IDs through the canonical catalog and retain the exact stream, total, rank, IDs, and names in the Native log.

The candidate must not call the normative oracle. Oracle calls are confined to the Native QA driver.

## Independent acceptance evidence

1. JavaScript BigInt host fixture: literal enumeration for n<=7 (16,064 permutations), 256 real-catalog boundary/inverse checks across all k for n=17 and n=47, and 132 invalid-rank/sequence checks.
2. Logo Native: independent literal enumeration for n<=6 (2,365 permutations), exact rank and unrank comparisons for every enumerated sequence.
3. Logo Native real-catalog boundaries: four ranks (first, last, ceiling midpoint, penultimate) for every k=1..17 and k=1..47, compared with the frozen normative unrank; 256 total boundary cases.
4. Logo Native invalids: zero and one-past-total for every real-catalog k, plus duplicate, zero, out-of-range, and wrong-length sequences; 132 checks.
5. Logo Native integration: real sauce/context comparison and both ASK calls, ranks, unranked IDs, catalog-name mapping, and roundtrips.
6. Pinned UCBLogo 6.2.5 commit a0215433f07384e4c42fe247525867f11e6f32f7; Native wall timeout 1,200 seconds; virtual-address limit 2 GiB; build parallelism 2.

Expected Native markers: ND_NATIVE_EXHAUSTIVE 2365; ND_NATIVE_BOUNDARY 256; ND_NATIVE_INVALID 132; ND_NATIVE_GUARDS 6; ND_NATIVE_CATALOG 3; ND_NATIVE_ASKS 2; ND_NATIVE_CHECKS 5679; ND_NATIVE_PASIS.

A PASS here accepts only this isolated name-rank/unrank QA subgate. It does not accept Stage2, prove the full five-field calendar date, or authorize production promotion.
