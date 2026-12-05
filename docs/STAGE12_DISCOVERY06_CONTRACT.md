# Stage 12 — DISCOVERY 06: visible-only legacy prior

PROJECT_ID: PC-BRANCH-CHAPEL-UKRAINIAN  
Base HEAD: 8da55057d34ae25f442b46caacad0b24383547aa
Implementation HEAD: 3140d7cd30939f995aef930fa733db83997d909a
Exact-head CI run: 47500882577 (QUEUED; not yet executed)  
Status: CLOSED_EXPECTED_RED  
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


## Stage 12 acceptance evidence

Exact source HEAD `3140d7cd30939f995aef930fa733db83997d909a`; tree `5c24c870d2df827c8bec8f818f410f8127c77f81`; run `47500882577`; Native job `145614397560`; Stage12 Native step COMPLETED/SUCCESS. Verify145614397402 and GMP145614397618 SUCCESS. Native job/run overall remains IN_PROGRESS only on independent research-only tail; no overall workflow SUCCESS claim.

Artifact15924667534 SHA256 `bb8469f01f6538466e8a751e02cb3445cadc41605b6107bfd11927f471ec1123`; ZIP CRC PASS; manifest7/7; source/tree exact. Chapel2.10.0; 52 checks; Native1 expected; runner0; valid production probe i=2/back=1/slot1 value `85810332001725416653016433262819893812`; three missing slots0,-2,-6, 3 EXPECTED_RED/0 MATCH; independent Python audit PASS; canonical names lock, production-oracle isolation and visible-only helper checks PASS. Stage12 CLOSED_EXPECTED_RED. Stage13 PATCH06 is separate and not started.


## תיקון טווח האינדקסים החיוביים

בדיקת Stage12 הראשונה עברה, אך סקירת הקוד גילתה שהטיפוס הוגבל בטעות ל-`[1..7]`. החוזה המקורי של visible history הוא 46 מקומות, ו-Patch06 יקרא גם slots חיוביים עד45. לכן `LegacyPrior` וה-store הייצורי הורחבו ל-`[1..46]`; בדיקות היחידה וה-oracle העצמאי מאמתים כעת slots 1,3,43,45. ה-expected-red נשאר ללא שינוי: slots 0,-2,-6 חסרים, ואין hidden fallback או Patch06 בשלב זה. נדרשת ריצת exact-head חדשה לפני פתיחת Stage13.


## Final range-hardening acceptance

Exact source HEAD `19d5e0e065b4406914bfce56919484c7435b95d2`; tree `712363b37ce94e9e8972fe568c072eb4052b178f`; run `47501792899`. Verify145617264467 and GMP145617264724 SUCCESS; Stage1–12 Native steps SUCCESS. Native job145617264661 remains in progress only on a separate research-only tail. Stage12 Native step SUCCESS; Chapel2.10.0; 54 checks; Native1 expected; runner0. Valid positive slots1,3,43,45 and missing slots0,-2,-6. Artifact15924554846 SHA256 `967cd8106fa3758cbfb223d53614ada4d888a4639e7ed5bb841b0aeddc0dab54`; ZIP CRC PASS; manifest7/7; independent audit, canonical names lock and production-oracle isolation PASS. Stage12 is CLOSED_EXPECTED_RED. Stage13/Patch06 is next.
