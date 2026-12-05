# Stage22 DISCOVERY11 — order at visible drop 46 is overwritten

## Authority and scope

Stage22 is the Discovery11 stage immediately following the accepted Stage21 PATCH10. The authoritative implementation prompt defines 46 visible drops, a per-drop bowl order, then 12 post-stirs. It specifies that the order from drop 46 is the one required for later bowl queries, while Patch11 must latch a copy before the post-stirs. This Discovery stage deliberately does not add that latch.

## Inputs

For each of the six existing branch-local date pairs:
- accepted Stage21 Patch10 context, including first visible drop and first-drop bowl state;
- the existing 46-row stone table and seven corrected hidden values;
- the fresh visible-drop history store, seeded with accepted drop 1;
- 45 remaining visible drops (i=2..46), each using prior visible drops or hidden values;
- alias-based Patch09 pours and snapshot/pending Patch10 bowl update;
- twelve post-stirs, each using a snapshot of the six bowls and its own one-based permutation.

## Deliberate Discovery11 behavior

The implementation records the order used for visible drop 46 for diagnostic comparison. The mutable legacy order is then overwritten by each of the 12 post-stir permutations. Discovery11 deliberately sets queryOrder to the final (12th) post-stir order, not the drop-46 order. There is no orderAt46Latch in this stage. Patch11 is the next stage and will add the latch.

## Measurable independent contract

- Six existing date pairs; exactly 46 visible drops per pair (276 records).
- Exactly 12 post-stirs per pair (72 saved-sum/order-number records).
- Exact drop-46 order and final post-stir order for all six cases (36 positions).
- Exact successor comparison for all six bowl IDs in all six cases (36 rows).
- Exact six final bowl values for every case (36 values).
- Independent Python oracle recomputes hidden values, all 46 sequential visible drops, every alias-based pour (including the per-drop 3*i, 5*i, 7*i terms), every snapshot bowl update, and all 12 post-stirs.
- Expected-red is accepted only if the drop-46 order is overwritten in 6/6 cases and the successor map differs in exactly 30/36 cases, with 6/36 controls.
- Chapel 2.10.0; compile <=240s; Native <=120s; VM <=4GiB; two Chapel threads; runner0; canonical names lock PASS; artifact ZIP CRC and manifest verified.

No Patch11 latch, Stage23, main, merge, release, or Stage6 acceptance is included here.
