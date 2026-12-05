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
2. Logo Native exhaustive shard: independent literal enumeration for n<=6 (2,365 permutations), exact candidate rank and unrank comparisons for every enumerated sequence. Expected 4,751 checks.
3. Logo Native real-catalog boundary shard: four ranks (first, last, ceiling midpoint, penultimate) for every k=1..17 and k=1..47, compared with frozen normative nr.unrank.names. Expected 256 boundary cases, plus 132 invalid cases, 6 guards, and 3 catalog checks (909 checks total).
4. Logo Native integration shard: real sauce/context comparison, both ASK calls, streams, ranks, unranked IDs, catalog-name mapping, expected totals, and roundtrips. Expected 2 ASK cases and 19 checks.
5. The three Native shards run as separate UCBLogo processes on the same exact QA commit and pinned interpreter a0215433f07384e4c42fe247525867f11e6f32f7. Each process has a 1,200-second wall timeout and 2 GiB virtual-address cap; build parallelism is 2. Each phase has a separate line-buffered log, exit code, and /usr/bin/time -v resource record. The workflow emits aggregate Native markers only after all three processes exit 0 and all phase markers/counts match.
6. Aggregate Native acceptance markers: ND_NATIVE_EXHAUSTIVE 2365; ND_NATIVE_BOUNDARY 256; ND_NATIVE_INVALID 132; ND_NATIVE_GUARDS 6; ND_NATIVE_CATALOG 3; ND_NATIVE_ASKS 2; ND_NATIVE_CHECKS 5679; ND_NATIVE_PASIS.

## Evidence-based execution split

The previous monolithic Native run 47515904919/job145661270190 at SHA 736b9bddb0532177fd0058c0c1e0137e5ebcc0e6 completed with exit 124 after its 1,200-second timeout. Its exact artifact 15931224292 had GitHub SHA-256 fc1d813f6d886a8e3872c7b6266aae7eb7f6a0159ee32b41680f6402a9d493aa; ZIP CRC passed; nd/manifest.sha256 was independently rehashed 6/6, and source-sha.txt matched 736b9bddb0532177fd0058c0c1e0137e5ebcc0e6. native-exit.txt was 124 and native.log was empty, so no assertion failure or mathematical mismatch was observed.

The preceding accepted production-quintet Native run 47435232436/job145398583040 used the same pinned UCBLogo build and independently computed production and normative sauce contexts. Its verified artifact 15894678948 (SHA-256 b4fe7bcd4de6d80b7c82b3db8431d963c15a0879001244862f2d757b2d626285) recorded 857.39 CPU seconds, 857.46 seconds elapsed, 99% CPU, and 23,152 KiB maximum RSS. This establishes that the sauce integration is itself a long-running Native workload. The new split changes only scheduling and observability: it does not reduce the 5,679 checks, weaken the oracle, alter production source, or accept Stage2.

A PASS here accepts only this isolated name-rank/unrank QA subgate. It does not accept Stage2, prove the full five-field calendar date, or authorize production promotion.
