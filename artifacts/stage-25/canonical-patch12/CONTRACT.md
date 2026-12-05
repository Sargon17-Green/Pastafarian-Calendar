# Stage25 / PATCH12 — select the next bowl from the DROP46 latch

Parent: Stage24/DISCOVERY12 accepted expected-RED at 69d3cfc57f6fa98da63ba97404da1a011f248735.
Normative rule: find queried_id inside order_at_46_latch and return its circular successor.

## Scope
Implement the authoritative successor selection in one isolated SQL function. The legacy fixed-name function from DISCOVERY12 remains available for diagnostics only; it must not determine selected_next_id.

No production files under sql/ may change. Preserve all accepted PATCH00–PATCH11 and DISCOVERY01–DISCOVERY12 definitions.

## Contract
Input: one six-element permutation of IDs 1–6 and one queried_id.

For a valid latch:
- locate queried_id using its position in the latch;
- return the following array element;
- wrap the final element to the first element;
- also return the legacy fixed-name result as a diagnostic only, and echo the latch.

Invalid latch shapes (not one-dimensional, lower bound not 1, length not 6, null/out-of-range/duplicate IDs) produce no result. A valid latch with queried_id absent produces a row with selected_next_id NULL. Null arguments produce no result through STRICT semantics.

## Acceptance gates
1. All 24 (case_id,queried_id) pairs from Stage24 are tested.
2. selected_next_id matches the independent circular-successor oracle for 24/24 queries.
3. legacy diagnostic remains visible and retains the Stage24 expected 5/24 matches and 19/24 mismatches under the explicit fixed-cycle assumption.
4. Candidate echoes the exact latch context for all 24 queries.
5. Invalid latch forms and absent queried IDs are rejected; repeated invocation is exact.
6. Previous function definitions unchanged; exactly one new SQL IMMUTABLE STRICT function.
7. PATCH13 absent; production sql/ unchanged; Stage01–24 regressions pass.

No main, merge, release or publication is authorized by this patch contract.
