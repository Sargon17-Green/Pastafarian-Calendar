# Stage23 / PATCH11

This isolated overlay captures the order memory immediately after DROP46 into a separate latch and carries it unchanged through all twelve post-stirs.

The ordinary order memory continues to be overwritten and therefore remains STIR12 at the final read. PATCH12's queried-ID successor selection is intentionally absent. No production sql/ file is modified.

Run the dedicated sql-tamil-canonical-patch11 workflow. The workflow replays Stage01–22, compares against the independent normative SQL oracle, runs the Python audit, and emits a hashed evidence archive.
