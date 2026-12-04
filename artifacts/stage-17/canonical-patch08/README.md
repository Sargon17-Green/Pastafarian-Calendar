# Stage17 — PATCH08

## What remains legacy

The Stage16 zero-based unrank primitive is deliberately retained unchanged. It accepts only ranks 0..719 and remains the legacy primitive.

## What PATCH08 adds

A single SQL IMMUTABLE STRICT adapter normalizes the raw SAVE visible-drop before calling that primitive. The source keeps all three required operations explicit:

1. regular_mod(drop - 1, 720) + 1
2. oneBased - 1
3. legacy_permutation_unrank0_discovery08(legacyRank0)

The -1 / +1 / -1 chain is intentionally not simplified.

## Validation

The independent reference exports 720 synthetic ranks, 184 frozen real visible drops from four cases and six edge values. Candidate checks compare PATCH08 to the normative reference and also prove that the Stage16 expected-RED route remains unchanged.

No production SQL files, main, merge or release are changed. Stage17 remains not accepted until the exact workflow logs and artifact are audited.
