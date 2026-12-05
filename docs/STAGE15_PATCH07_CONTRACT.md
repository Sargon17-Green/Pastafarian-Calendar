# Stage 15 — PATCH 07: sentinel-corrected visible-grind table

PROJECT_ID: PC-BRANCH-CHAPEL-UKRAINIAN  
Base HEAD: 7e450250136623767ed1e7b33f3821e505741727  
Status: IMPLEMENTED_CI_PENDING

## Canonical contract

Patch07 inserts exactly one sentinel row at table index 0. The eleven real grind rows remain at direct indexes 1..11. The loop and coefficient formulas are unchanged; only the table shape is corrected. The sentinel row is not consumed by the grind loop.

## Production route

`makePatch07Context -> Patch07Dispatcher -> patchedVisibleDrop`, entered only from an accepted Stage14 Discovery07 context. It uses the accepted Stage13 `priorPatch` for p1, p3 and p7, the accepted Patch04 stone table, and Stage11 work counts. The first visible drop (i=1) is probed over the same four fixed day pairs.

The Stage14 expected-red evidence remains immutable in the context: ten shifted grind values and missing index 11 are retained. Patch07 separately computes the corrected eleven-grind value.

## Acceptance gate

- Chapel 2.10.0; compile timeout 240 s; Native timeout 60 s; VM cap 4 GiB.
- Stage1–14 regression steps and canonical names lock pass on the exact source HEAD.
- Sentinel table domain is exactly 0..11; index 0 is the all-zero sentinel; real rows occupy indexes 1..11.
- Exactly 44/44 intermediate grind values match an independent Python implementation of the normative table.
- Exactly 4/4 final visible-drop values match the normative oracle for i=1.
- Base value is unchanged from Stage14; prior mapping and Stage12 scar are preserved.
- Production modules do not import `NormativeOracle`; independent audit does not import Chapel code or fixtures.
- Native exit 0; runner exit 0; source HEAD/tree, compiler, logs, differential output, exit codes and SHA-256 manifest retained.

## Boundaries

Stage15 corrects only the visible-grind table indexing. It does not build the complete 46-drop timeline, reorder drops, or implement bowl/sauce stages. Stage16 DISCOVERY08 follows only after acceptance. No main, merge or release.
