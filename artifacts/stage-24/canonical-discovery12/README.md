# Stage24 / DISCOVERY12

This isolated diagnostic models the legacy fixed-name next rule as 1→2→3→4→5→6→1 because the specification names oldNextBowlFixedName(id) but does not provide its body, and no corresponding SQL implementation exists in this branch's production source.

The wrapper carries the Stage23 latch as context only. The independent oracle computes the circular successor from the latch and measures the expected divergence. Expected result under the explicit assumption: 24 queries, 5 matches, 19 mismatches. PATCH12 is not implemented; production sql/ remains unchanged.
