# Stage 12 — DISCOVERY 06: visible-only legacy prior

PROJECT_ID: PC-BRANCH-CHAPEL-UKRAINIAN  
Base HEAD: 8da55057d34ae25f442b46caacad0b24383547aa
Implementation HEAD: 3140d7cd30939f995aef930fa733db83997d909a
Exact-head CI run: 47500882577 (QUEUED; not yet executed)  
Status: CI_QUEUED  
Previous stage: Stage11 PATCH05 CLOSED_PASS

## Canonical contract

Source: `06-implementation-prompt.md`, section 4, “The precise history that did not know about hidden drops”.

Raw helper:
```text
legacyPrior(dropStore, i, back)
    -> dropStore[i-back]
```

The helper sees only the visible store. For `i-back >= 1`, it reads that visible slot. A nonpositive slot yields a missing value; it does not know about hidden history.

Timeline used only by the test oracle:
- slot 0 -> hidden1
- slot -1 -> hidden2
- slot -2 -> hidden3
- ...
- slot -6 -> hidden7

## Production route

Visible-drop computation does not start in this stage. The actual production chain performs one valid probe:
- i=2
- back=1
- slot=1

Visible probe store slot1 contains the current corrected Patch05 hidden1 value. Raw `legacyPrior` must actually read that slot. This proves the helper is wired into the production chain; it is not a new calendar semantic input.

## Expected-red cases

Three separate missing-history cases:
- i=1, back=1 -> slot0 -> expected hidden1, but raw helper returns missing
- i=1, back=3 -> slot-2 -> expected hidden3, but raw helper returns missing
- i=1, back=7 -> slot-6 -> expected hidden7, but raw helper returns missing

Expected: 3 EXPECTED_RED, 0 MATCH. Invocation-owned scar state records i, back, slot, value/hasValue; the valid production probe stores its value separately.

## Prohibited future fixes

Stage12 does not include:
- `priorPatch`;
- `hiddenK=1-slot`;
- `hiddenByNearness` fallback for nonpositive slots;
- visible-drop grind logic or builder;
- Stage13 or later corrections.

Production code does not import `NormativeOracle`; it is test-only. Independent Python audit reconstructs corrected Patch05 hidden1 to verify the valid production probe and checks the three missing slots.

## Measurable gate

- Chapel 2.10.0; compile timeout 240s; Native timeout 60s; VM cap 4 GiB.
- Stage1–11 regressions and canonical names lock.
- Production probe: exactly once, i=2/back=1/slot1, value equals Patch05 hidden1.
- Missing cases: exactly 3, slots 0,-2,-6, hasValue=false, value=0.
- Raw helper reads only `dropStore[i-back]`; no hidden fallback.
- Native exit1 expected; runner exit0; independent Python audit PASS; artifact contains source HEAD/tree, compiler, logs, outputs, exit codes and SHA-256 manifest.

## Scope

Stage12 only. No Stage13/Patch06, main, merge, release, or canonical-name changes.
