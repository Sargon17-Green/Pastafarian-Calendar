# Stage20 DISCOVERY10 — in-place bowl contamination

## Contract reconciliation (2026-12-05)

Authoritative source: 06-implementation-prompt.md revision 3, lines 731–741, 2050–2073, 3726–3754. The historical defect reads and writes the same mutable working bowls sequentially in order positions 1..6, with circular predecessor/successor. The historical snapshot repair is expressly excluded from this stage. The prior historical probe record identifies positions 2,3,6 as **required** red probes, not an exhaustive divergence set (position 1 must agree; additional later contamination may occur). No foreign branch source or fixture is imported.

Input: existing six Stage19 date pairs, first actual drop i=1, accepted Patch08 order and Patch09 pours (positions 4–6 zero), original first stone row. Preserve input bowls, trace and earlier outputs; mutate only a working array. Formula is SAVE(s² + 5*working[prev]*working[next] + i*position), with s=current+2*prev+3*next+pour+drop+stoneByPos. SAVE uses modulo 2^127−1, one-based.

Independent exact arithmetic reconnaissance (JavaScript BigInt) on the six existing branch-local pairs:
| case | rank0 | order | divergent positions |
|---|---:|---|---|
|1|350|3,6,4,2,1,5|2,3,4,5,6|
|2|177|2,4,3,5,6,1|2,3,4,5,6|
|3|90|1,5,6,2,3,4|2,3,4,5,6|
|4|654|6,3,2,1,4,5|2,3,4,5,6|
|5|0|1,2,3,4,5,6|2,3,4,5,6|
|6|719|6,5,4,3,2,1|2,3,4,5,6|

Thus 6/6 position-one controls, 18/18 required RED, 12/12 additional divergent positions. All 36 output rows must be compared to a separate Python oracle, including exact old, pour, working and snapshot values. Do not hide additional divergences or adjust the fixture to force exactly three total divergences. Snapshot computation exists only in QA. No Stage21 repair.

Gate: all Stage1–19 regressions, exact-source Chapel 2.10.0, compile <=240s, Native <=60s, VM<=4GiB, two threads; Native exit1 *with* expected-red marker, independent audit and runner exit0, canonical names lock, retained archive CRC and manifest. Not accepted until evidence verified. Stage6 NOT_CLAIMED. No main/merge/release.

Prior Stage19 exact run 47529699606 now COMPLETED/SUCCESS, all three jobs completed successfully; existing retained evidence unchanged.
