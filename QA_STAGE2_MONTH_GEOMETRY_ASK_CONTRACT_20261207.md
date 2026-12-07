# Stage 2 — production ASK(3,30/31) × month geometry v2 (QA only)

Project: PC-BRANCH-LOGO-IDO. Date: 2026-12-07. Status: QA_INTEGRATION_PENDING.

This work is confined to the existing QA branch. It adds a candidate wrapper, Native driver, independent host oracle and source-locked workflow. It does not modify production source or tests, the canonical Logo+Ido branch, main, merge, release, or Stage 2 acceptance.

## Frozen input

Accepted Year-5000 anchor artifact 15539081132; outer SHA-256 0b6fb8a34fecc63e9035d2982211dee1664c793958c22cc2a381ca16361b030d. Outer/nested manifests, ZIP CRCs and Native exit were checked. Anchor source SHA 1e50d24edf7cf70d5841461fc19ceb08d2dbbc8a is an ancestor of QA base 2cdc595b28796690b20de4d403d5755f46432d1b. The intervening comparison contains no production-source change; six edits in the normative reference are local-result captures in gate-extension routines, not year-5000, sauce or ASK mathematics.

Year record: 5000; open/close gate indices -4/+4; open/close days -15057703/-15053459; span L=4244. Calculation day is nr.foundation; sauce target is openDay+1.

## Candidate contract

For canonical BI opening and closing days, L=closing-opening must satisfy 4<=L<=5781.

- Kmin=ceil(L/123), Kmax=min(47,floor(L/4)), N=Kmax-Kmin+1. For L=4244, K=35..47 and N=13.
- Month count uses production ASK selector (queriedId=3, seal=30), one-based rank in [1,N], and returns Kmin+rank-1.
- For selected K, month-length N is the exact number of ordered K-tuples summing to L with each component in [4,123]. Production ASK selector (3,31) chooses the one-based lexicographic rank; v2 unrank returns the tuple.
- Malformed context, reversed/out-of-domain span, zero count, malformed stream, noncanonical count/rank or out-of-range rank returns [].

The candidate module does not call the test oracle. Production sauce is built through the existing workcount, stones, hidden, visible-46 and sauce pipeline. No src/ file is changed.

## Independent evidence and limits

The Native driver compares all six production sauce bowls and the order-46 latch against separately constructed normative sauce, then compares production ASK(3,30/31) streams with independent nr.ask streams. Month-count rank is cross-checked with normative nr.choose.rank. A separate Node BigInt oracle verifies both chooser ranks, exact bounded-composition count, lexicographic unrank vector, sum, bounds and inverse rank. Its DP is checked against literal enumeration; its chooser formula is checked against a literal step walk over 1,250 small-base cases. The existing Python choose-rank oracle generates 39 Native cases / 156 assertions, including wide dispatch and invalid inputs.

Run headless UCBLogo 6.2.5 at upstream commit a0215433f07384e4c42fe247525867f11e6f32f7. Each Native process is limited to 2 GiB virtual memory (ulimit -v 2097152); choose-rank timeout 900s; integration timeout 2400s. Preserve exact source SHA/blob locks, anchor evidence, raw logs, exit codes, resource logs, host results and complete SHA-256 manifest.

Required markers: QR_NATIVE_CASES 39, QR_NATIVE_CHECKS 156, QR_NATIVE_PASS; MGI_NATIVE_CHECKS 21, MGI_NATIVE_PASIS; MGI_INDEPENDENT_DP_DIFFERENTIAL=PASS. Queued/in-progress is not PASS; timeout or missing marker is not acceptance. This is an integration subgate only: no weave, month names, cutlet materialization, five-field calendar date, Stage 2 acceptance or canonical promotion.
