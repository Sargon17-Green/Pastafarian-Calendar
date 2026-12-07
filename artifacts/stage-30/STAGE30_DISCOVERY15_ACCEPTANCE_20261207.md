# Stage30 — DISCOVERY15 acceptance

**Status:** ACCEPTED_EXPECTED_RED  
**Branch:** `SQL+தமிழ்`  
**Tested commit:** `29bc0ae57600f0207af31166df90d27aeea86933`

## CI and immutable evidence

- Stage30 workflow: run `47882106587`, job `146849304877`, **success**.
- Stage30 artifact: ID `16088620965`, 2,790,538 bytes, SHA-256 `9054897cd989f875d11e66f48d92fb124c634ac2fb2f5ae299e8568d21b26b03`.
- Artifact integrity: ZIP CRC `123/123`; internal SHA-256 manifest `122/122`; source SHA-256 manifest `247` entries.
- Exact source locks: Stage30 overlay `5/5`; canonical production sauce/gap modules `sql/07–13`, `7/7`.
- PostgreSQL `17.12`; reference exit `0`; candidate exit `0`; DISCOVERY15 exit `0`.
- Stage01 Native: run `47882106542`, job `146849305304`, artifact ID `16088422685`, SHA-256 `3fa37b36e71e81f6a656a95dffc4b4d390e14bff331e9fd620b64a6bcbb375bb`, CRC `3/3`; counts `52/52;7/7;3/3;4/4`.
- Canonical Names Lock: run `47882106607`, job `146849304370`, **success**.
- All Stage01–29 regression gates passed in the Stage30 workflow on the tested commit.

## DISCOVERY15 coordinate result

- Independent integer audit: **PASS, 20/20**.
- Positive controls: `10/10` exact.
- Negative signed offsets: `10/10` expected RED; the legacy-minus-normative coordinate difference is `2 × abs(signed_step)`.
- Invalid input cases: `7/7`.
- Previous function definitions unchanged.
- Exactly two new Stage30 functions; both `IMMUTABLE STRICT`.
- No production SQL source was changed.

## Actual oneGateGap production-path probes

The isolated candidate loaded the exact, blob-locked production chain `sql/07_stage02_bowls.sql` through `sql/13_stage02_gate_gaps.sql`, then snapshotted the pre-existing definitions and ran the Stage30 overlay. The path preflight confirmed `sauce`, `ask_bowl`, `choose_rank`, and `gate_gap_signed` were present.

The bounded probe ran all eight signed offsets. Positive controls matched; all four negative cases diverged between the signed normative day and the legacy positive-magnitude day:

| Signed step | Normative day | Legacy day | Canonical gap | Legacy gap |
|---:|---:|---:|---:|---:|
| -922 | -15056593 | -15054749 | 125 | 669 |
| -45 | -15055716 | -15055626 | 827 | 766 |
| -2 | -15055673 | -15055669 | 441 | 818 |
| -1 | -15055672 | -15055670 | 503 | 345 |
| +1 | -15055670 | -15055670 | 345 | 345 |
| +2 | -15055669 | -15055669 | 818 | 818 |
| +45 | -15055626 | -15055626 | 766 | 766 |
| +922 | -15054749 | -15054749 | 669 | 669 |

The independent Python audit in the successful workflow reported:

- `DISCOVERY15_COORDINATE_AUDIT=PASS POSITIVE=10 NEGATIVE_RED=10`
- `DISCOVERY15_GAP_PROBE_AUDIT=PASS CASES=8 LEGACY_GAP_DIVERGENCES=4/4`

Thus the gap result is measured from the actual sauce/gap path, not inferred from coordinate differences.

## Acceptance boundary and next stage

Stage30 is accepted as **EXPECTED_RED**. No production SQL, main branch, merge, or release was changed.

**NEXT:** Stage31/PATCH15. The canonical scope is recovered: preserve `oldGateQuestionDay(magnitude)=FOUNDATION+magnitude`; apply the correction only for negative signed steps, mapping them to `FOUNDATION-abs(step)`; preserve the positive control. PATCH15 was not implemented in this Stage30 acceptance commit.
