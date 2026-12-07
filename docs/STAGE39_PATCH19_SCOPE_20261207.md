# Stage39 / PATCH19 — year-number-only structure cache with guards

## Canonical stage

The 55-stage map makes Stage39 the PATCH19 stage immediately after accepted Stage38 / DISCOVERY19. The canonical contract retains the intentionally poor map key year.number; it does not replace that key with a composite key.

## Measurable contract

- One process-wide cache, protected by a critical section.
- The map key is exactly the selected year.number (decimal representation of the bounded TBigInt year number).
- Each value entry stores:
  - exact calculationDayFingerprint (cDay, not a lossy hash);
  - exact openGate;
  - exact closeGate;
  - an opaque immutable IYearStructureCacheValue.
- A hit is permitted only if all three guards compare exactly. Any mismatch returns MISS and does not evict the existing entry.
- A put for an existing year-number key replaces that one entry. Different year numbers remain separate keys.
- The cache value is an immutable interface so later structure classes can be cached without exposing mutable global semantic state. The complete year-structure type and builder are not introduced by this stage.
- The API is a production extension point for the later main dispatcher; this stage does not claim that full CalendarDate or structure construction is implemented.

## Native acceptance gates

- FPC 3.2.2, -Cr -Co, bounded to 2 GiB virtual memory and 120 seconds CPU time.
- Use the real production Year5000 and NextYear selector to obtain the cache identity.
- Deterministic checks: exact hit; mismatch independently in calculation day, opening gate and closing gate; mismatch does not evict; same-key replacement; distinct year key; same-guard value replacement; clear.
- Concurrent stress: eight threads × 1,000 writes/reads against the same year-number key with unique guard tuples. Misses are permitted under concurrent replacement; wrong hits are not. Final map count must be one.
- Independent Python model verifies every deterministic result, thread bounds, and static key/guard/locking source contract.
- Artifact includes exact source/tree/parent receipt, locked source blobs, FPC version, compile/runtime logs, actual TSV, oracle log and SHA-256 manifest.
- Existing production year-selection and BigInt dependencies remain byte-identical; no previous stage is rewritten.

## Scope boundaries

No Stage40 / DISCOVERY20 before Stage39 acceptance. No main, merge or release.
