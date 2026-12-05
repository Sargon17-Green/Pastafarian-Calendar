# Stage23 / PATCH11 — latch the DROP46 order

Parent: Stage22 accepted expected-RED at 6efa32a2ca2037e40f48da7310634c2acff1ef11.
Normative source: 06-implementation-prompt.md, Patch11 lines 742–751. Clone the current order immediately before the post-stir loop and never write the latch again.

## Scope
Add exactly one isolated SQL candidate function that captures the order written by DROP46 in a separate immutable state value, then preserves it across all 12 post-stirs. The general order memory must continue to be overwritten by each post-stir; at the end it must still read STIR12. This stage adds the latch only. It does not implement PATCH12's queried-ID successor selection.

No production files under sql/ may change. Preserve all accepted PATCH00–PATCH10 and DISCOVERY01–DISCOVERY11 definitions.

## Contract
Input: the four frozen Stage10/18 cases, each with six initial bowls and 46 visible drops (184 frozen rows total).

At step 46:
- capture the order memory returned by the accepted PATCH10 snapshot route into order_at_46_latch;
- store it exactly once;
- make it observable in the step-46 trace entry.

At steps 47–58:
- preserve order_at_46_latch without modification;
- allow the general order memory to be overwritten by STIR01 through STIR12;
- keep queried_order equal to the final general memory (STIR12), proving PATCH12 has not been implemented.

The returned trace records the latch as null for steps 1–45 and as the same DROP46 order for steps 46–58. The trace is diagnostic; the separate returned latch is the state under test.

## Acceptance gates
1. Independent normative SQL oracle derived from the accepted Stage22 reference trace.
2. Four cases and 232 exact steps; all candidate trace, latch, queried order and final bowls match the independent oracle.
3. Exactly 180 pre-latch null observations and 52 post-latch constant observations.
4. Four final latches equal their own DROP46 order; final general memory remains STIR12.
5. The foundation_equal anchor remains DROP46 [4,5,2,3,6,1] and STIR12 [1,6,5,2,4,3].
6. Independent Python audit passes.
7. Previous function definitions unchanged; exactly one new SQL IMMUTABLE STRICT function.
8. Invalid inputs and repeated invocation are checked.
9. PATCH12 successor logic absent; production sql/ unchanged; Stage01–22 regressions pass.

No Stage24, main, merge, release or publication is authorized by this contract.
