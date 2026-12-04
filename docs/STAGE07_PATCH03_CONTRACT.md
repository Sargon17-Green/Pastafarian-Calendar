# Етап 7 — PATCH 03: виправлення відстані між тегами

Status: CLOSED_PASS on exact HEAD 9d12944f78bed5f667cc13c0a6f4de87cadc5901.
Canonical contract: 06-implementation-prompt.md, lines 668–684 and 956–964.

## Contract

Input: two arbitrary signed bigint days c,t and the actual Stage 6 Discovery03 result.
Output: a separate patch03CorrectedOutput. Compute chronological=abs(t-c); if the legacy result differs, replace the local value; return the corrected value + 1. Historical tags and discovery03LegacyOutput remain unchanged. Previous routes remain unchanged. Only status/phase control routing; metrics and branchTrace are observational.

## Acceptance evidence

- Exact HEAD: 9d12944f78bed5f667cc13c0a6f4de87cadc5901.
- Run: 47415289854; Native job: 145329252627; all three workflow jobs completed SUCCESS.
- Chapel 2.10.0; Stage 7 Native 42/42; Stage 6 expected RED preserved (42/42, 26 divergences, 16 controls).
- Reversal symmetry, same-day=1, status/phase-only routing, trace/metric isolation and canonical names lock passed.
- Artifact ID 15884921306; SHA-256 ddf4f3be8bd4ed5117ec1935040d46c4a122edbc3f7206af5c048d62517edf95; CRC/manifest 7/7 verified.

The separate checked production-weaving integration gate also passed on this HEAD. That result is not a merge, release, or change to the Stage 7 contract. Stage 8 DISCOVERY04 is a separate next stage; Stage 9 PATCH04 is not part of Stage 7.
