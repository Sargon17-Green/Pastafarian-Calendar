# Stage25 / PATCH12

This isolated patch selects the next bowl by finding queried_id in the DROP46 latch and returning its circular successor. The old fixed-name selector remains diagnostic only.

The candidate validates that the latch is a one-dimensional, lower-bound-1 permutation of IDs 1–6. Expected result: 24/24 selected successors match the independent oracle; the legacy diagnostic remains 5/24 matches and 19/24 mismatches under the explicit Stage24 assumption. Production sql/ remains unchanged.
