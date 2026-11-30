# v312 — generic full-state DP through five labels

## Purpose

This extends the direct remaining-vector model from three labels to a generic number of labels. It deliberately does not use binomial coefficients or a weighted suffix recurrence. It is a reference model for bounded month counts, not a proposed 45-month production algorithm.

## State and transition rule

A state consists of the complete remaining-occurrence vector r, an opened prefix length o, and a closed prefix length c. The active labels are exactly c+1 through o.

A legal transition either:
- emits an occurrence from an already-open active label; its final occurrence is legal only for the first active label, or
- emits the first occurrence of the next unopened label and increments o.

The completion count is the sum of the completion counts of every legal successor. The mixed-radix memo key encodes every component of the remaining vector plus o and c. Unranking walks the same legal transitions in ascending label order and subtracts successor counts.

No binomial coefficient, factorial, weighted suffix sum, or aggregate remaining-token shortcut is used.

## Independent validation layers

1. All 37 small families from the accepted v308 multiset-permutation artifact are rechecked at every rank: 4,887 ranks and 54,590 positions.
2. Three five-label small families are independently enumerated as labelled set partitions of the position set. For each label, choose its positions; require the minima and maxima of successive label-sets to increase. The resulting 222 valid words are compared rank-by-rank with the generic full-state DP.
3. A four-label subfamily is selected from actual canonical month indices 24, 32, 40, and 41 (1-based), with lengths 39, 50, 40, and 25. The generic DP counts this 154-day subfamily and compares first, middle, and final ranks with the pinned Ada GMP component.

## Explicit limitation

The direct full-state model grows multiplicatively with the remaining-count ranges. The four-label real subfamily already visits 1,866,178 memo states. This validates the model beyond three labels, but does not make it tractable for all 45 labels. The result is not an independent full-45-month count, not whole-year acceptance, and not engine admission.

No F(c,t) or native date calls; no source changes to the converter; no merge, release, or new native soak dispatch.
