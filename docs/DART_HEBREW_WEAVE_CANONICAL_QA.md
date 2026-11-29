# Independent canonical §U/§V differential

PROJECT_ID: PC-BRANCH-DART-HEBREW. QA only; KEEP_A_DEFAULT; no release.

## Failure history

On source `ed3dd106a252b8a634adf79a1a09742a760f0f5e`, the original full reverse-word oracle computed the canonical total in 88,440 cells, but expected-word unrank exceeded the 50,000,000-cell aggregate budget. This was a real failure, not a PASS. The first rank-identity version still recomputed a full suffix DP for every lexicographically smaller child and also exceeded the same budget on source `8849719dee59270188f8fe7e34844e9451018289`. The limit was not raised.

## Exact lexicographic proof

The gate uses rank identity, not materialized unrank. The normative Foundation reference independently selects year 5000, derives the §U month-count/length vector, and supplies the bowl 4 / seal 32 stream. The production planner emits a candidate word. The independent oracle validates every transition and computes its one-based lexicographic rank. The expected rank is derived only from the full-DP count and normative stream, never from the candidate word.

For a fixed length vector, legal words are totally ordered and the rank map is bijective onto `[1,count]`. Therefore, a legal production word whose independently calculated rank equals the normative expected rank is exactly the unique word selected by that rank.

## Fast independent rank representation

`qa/weave_rank_factor_oracle.cjs` has no production imports. It combines two independently derived representations:

1. The unopened-label suffix is counted by the reverse-word gap-insertion DP. For a fixed active subsequence of length `L`, one additional unrestricted pseudo-label insertion computes the number of valid interleavings `U(L)`.
2. For active remaining counts `a_0,...,a_{k-1}`, whose last occurrences must remain ordered, the number of active-only words is
   `A(a) = product(j=1..k-1, choose(S_j - 1, a_j - 1))`,
   where `S_j = a_0 + ... + a_j`. The child block for an active choice is `A(child) * U(L-1)`. All smaller active children share the same `U(L-1)`, so their active counts are summed before one multiplication. Exact integer-division assertions guard the derived ratios.
3. The existing full reverse-word oracle `qa/weave_reverse_oracle.cjs` remains unchanged. It cross-checks all bounded-domain words and independently recomputes the canonical total; the fast oracle separately ranks the canonical production word.

The fast-oracle self-test covers 46 vectors and 1,594 legal words, plus a 13-label interior rank and a 47-label / 5,640-token case. It reports and charges both full-DP and fast-oracle cells to the aggregate budget.

## Local preflight (not CI acceptance)

Using the production word retained in artifact `15332200537`:

- The original full-DP canonical count (88,440 cells), production count, and fast-oracle count are exactly equal.
- The fast-oracle rank and production normative rank are exactly equal.
- Exhaustive cross-check: 46 vectors / 1,594 words PASS.
- Bounded self-test cells: 1,230,874 (full DP + fast oracle).
- Canonical full-DP count: 88,440 cells.
- Canonical fast rank: 3,777,040 cells; local Node time: 7,786 ms.
- Combined self-test + full count + canonical rank: 5,096,354 cells.

These are local preflight measurements only. The exact-SHA CI run remains required.

## Acceptance limits and evidence

The aggregate cell budget remains 50,000,000, the outer watchdog remains 1,000 seconds, and Node heap remains 512 MiB. The harness deducts the bounded self-test and full-DP canonical count before the fast rank process runs. It retains self-test input/output, full-count input/output, rank input/output, stderr, and the production word. Format, analysis, normative year/§U vector, independent full-DP count, fast/full count equality, seal32 rank, exact rank identity, cell budget, and elapsed budget are all required. No production source changes. This slice covers one canonical year only, not universal arbitrary-domain proof.
