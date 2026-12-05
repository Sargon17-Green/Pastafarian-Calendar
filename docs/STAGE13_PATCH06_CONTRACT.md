# Stage 13 — PATCH 06: map nonpositive prior slots to hidden history

PROJECT_ID: PC-BRANCH-CHAPEL-UKRAINIAN  
Base HEAD: 35a3fffe5b62d51f9408c1231f5b26d8de2f7fab  
Status: IMPLEMENTED_CI_PENDING

## Canonical contract

Original source: `06-implementation-prompt.md`, section 4, “PriorPatch”.

The patch adds a separate adapter and must not alter the Stage12 raw helper:

```text
priorPatch(dropStore, hiddenStore, i, back):
    slot = i - back
    if slot >= 1:
        return legacyPrior(dropStore, i, back)
    hiddenK = 1 - slot
    return hiddenByNearness(hiddenStore, hiddenK)
```

Two branches only:
1. Positive slot: delegate to the unchanged `legacyPrior` and return the visible-history value.
2. Nonpositive slot: calculate `hiddenK=1-slot` and read the corresponding hidden value with `hiddenByNearness`.

The Stage12 raw helper remains visible-only and continues to report missing for slots 0, -2 and -6. Patch06 does not retrofit or modify that helper.

## Real route

`makePatch06Context` calls the accepted `makeDiscovery06Context`, validates its status/phase, and preserves all Stage1–12 context. The dispatcher calls `priorPatch` for:
- i=1, back=1..7, producing slots 0,-1,-2,-3,-4,-5,-6 and hidden indices1..7
- i=2, back=1, producing positive slot1 and delegating to raw `legacyPrior`

The Stage12 positive slot1 value is a bounded probe fixture, not a computed visible-drop semantic output. Unit tests separately exercise positive slots1,3,43,45 against a 46-entry visible-history fixture.

No visible-drop grind, visible-drop recurrence, or later-stage code is included in this patch.

## Acceptance gates

- Chapel 2.10.0; compile timeout 240 s; Native timeout 60 s; virtual memory cap 4 GiB.
- Four fixed day pairs (F=-15055671):
  1. (F,F+1)
  2. (F+2,F-3)
  3. (F+12345,F+67890)
  4. (F,F)
- For each pair, all seven nonpositive slots map to the normative hidden values: 28/28 exact outputs.
- Positive helper delegation works for slots1,3,43,45.
- Stage12 missing slots and expected-red counts remain unchanged; raw LegacyPrior source remains free of hidden mapping.
- Stage1–12 regression steps pass on the exact source HEAD.
- Production modules do not import `NormativeOracle`; test-only normative oracle and independent Python audit agree.
- Native exit0 and runner exit0; retain source HEAD/tree, compiler, logs, differential output, runner exit and SHA-256 manifest.

## Boundaries

Stage13 adds only PATCH06 / `priorPatch`. It does not change Stage12 `legacyPrior`, does not add the visible-drop grind or recurrence, and does not implement Stage14. No main, merge, release, or canonical-name changes.
