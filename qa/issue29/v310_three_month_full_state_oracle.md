# v310 — direct full-state three-month oracle

## Purpose and boundary

This is a separate exact count/unrank model for three consecutive months. It does not evaluate the calendar function F(c,t), does not alter any converter source, and does not release Issue #29's native-dispatch hold.

It deliberately avoids the suffix/binomial factorization used by the Python REF-41, Kotlin PROD-KT-CY, and the corrected Ada GMP component. It keeps the remaining-occurrence vector for the three labels and sums counts over legal next-symbol transitions.

## State and legal transitions

A state is (r1,r2,r3, opened, closed), where ri is the number of occurrences of label i not yet emitted, opened is the length of the opened label prefix, and closed is the length of the closed label prefix. Thus the active labels are exactly closed+1 .. opened.

A legal next symbol is either:

1. An already-open active label i with ri > 0; its final occurrence may be emitted only when i = closed+1, because labels must close in ascending order.
2. The next unopened label opened+1, whose first occurrence is emitted and which is thereby opened.

Every accepted word corresponds to exactly one path from (L1,L2,L3,0,0) to (0,0,0,3,3). The number of completions of a state is the sum of the completion counts of its legal successor states. No binomial coefficient, factorial, suffix weighted-prefix table, or aggregate remaining-token factor appears.

## Three-label state classes

For compact storage, the full remaining vector is retained wherever more than one label is active:

- D30(r1,r2,r3): all three labels opened, none closed.
- D31(r2,r3): all three opened, label 1 closed.
- D21(r2): labels 1 and 2 opened, label 1 closed.
- D20(r1,r2): labels 1 and 2 opened, none closed.
- D10(r1): only label 1 opened.

When only the final label remains active, the completion count is 1. The initial count is D10(L1-1) after the first occurrence of label 1 has been emitted.

The table recurrences are direct sums over legal next symbols. For example:

D30(r1,r2,r3) =
  (r1 > 1 ? D30(r1-1,r2,r3) : D31(r2,r3))
  + (r2 > 1 ? D30(r1,r2-1,r3) : 0)
  + (r3 > 1 ? D30(r1,r2,r3-1) : 0).

The corresponding rank/unrank operation walks those same legal transitions in ascending label order, subtracting the exact completion count of each earlier block. It therefore uses the direct state table rather than a binomial block formula.

## Validation plan and limits

1. Re-run all ranks of the nine three-month small families available in the previously accepted v308 exhaustive-permutation artifact. This validates every rank and word against a direct multiset-permutation oracle.
2. Apply the full-state model to all 43 contiguous three-month windows of the archived 45-month / 4,244-day geometry. For each window, compare exact count and unrank at rank 1, the middle rank, and the final rank against the pinned corrected Ada GMP component.
3. Keep the conclusion local: these are overlapping three-month subfamilies. They are not an independent count of the complete 45-month family, do not establish full-year correctness, and do not prove historical independent origin of any production engine.
4. No F(c,t) calls, no native calendar-date calls, no annual credit, no engine admission, no merge, and no release.
