# Stage24 / DISCOVERY12 — fixed-name next-bowl diagnostic

Parent: Stage23/PATCH11 accepted GREEN at c4c477610bf46fdd464a3e23186e3f73aeff9205.
Normative discovery basis: the four Stage23 DROP46 order latches.

## Explicit legacy-rule assumption
The project specification names oldNextBowlFixedName(id) but does not define its body. No corresponding function exists in the SQL production source files inspected for this branch. For this isolated discovery only, operationalize “fixed-name next” as the fixed circular ID order 1→2→3→4→5→6→1. This is an explicit, reviewable assumption, not a claim that the historical function body was recovered. If an authoritative legacy implementation is later found, its mapping supersedes this model before acceptance.

## Scope
Observe the fixed-name legacy successor in a diagnostic query wrapper that receives the Stage23 latch as context but does not use it to choose the next ID. Do not implement PATCH12. In particular, no candidate function may search the latch for queried_id or select its circular successor. The independent oracle may compute that successor to identify the expected divergence.

No production files under sql/ may change. Preserve all accepted PATCH00–PATCH11 and DISCOVERY01–DISCOVERY11 definitions.

## Contract
Input: four Stage23 latch arrays, each containing bowl IDs 1–6; query each of the six IDs once (24 queries total).

Legacy candidate behavior:
- old_next_bowl_fixed_name_discovery12(id) returns id+1, except 6 returns 1.
- legacy_next_bowl_query_discovery12(latch,id) returns that fixed-name result and echoes the latch as diagnostic context.
- The latch is not used to select the legacy result.

Independent oracle:
- locate queried_id in the Stage23 latch;
- take the next array element, wrapping the last element to the first;
- compare that circular successor with the legacy fixed-name result.

## Expected discovery under the explicit assumption
From the four accepted Stage23 latches:
- foundation_equal: 3 matches, 3 mismatches;
- before_after: 1 match, 5 mismatches;
- after_before: 1 match, 5 mismatches;
- modulus_gap: 0 matches, 6 mismatches.

Total: 24 queries, 5 matches, 19 expected-RED mismatches.

## Acceptance gates
1. The four exact Stage23 latch arrays are consumed; 24 unique (case_id,queried_id) pairs.
2. Independent SQL oracle derives circular successor from latch position, not from the legacy fixed-name function.
3. Candidate output matches the assumed legacy fixed-name rule and echoes the exact latch context for all 24 queries.
4. Exactly 19/24 legacy-vs-oracle mismatches and 5/24 matches, with the per-case counts above.
5. Independent Python audit recomputes the circular successor and mismatch counts.
6. Previous function definitions unchanged; exactly two new SQL IMMUTABLE STRICT diagnostic functions.
7. PATCH12 successor-selection implementation remains absent; production sql/ unchanged; Stage01–23 regressions pass.

No Stage25/PATCH12, main, merge, release or publication is authorized by this discovery contract.
