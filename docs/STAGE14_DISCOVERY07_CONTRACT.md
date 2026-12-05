# Stage 14 — DISCOVERY 07: legacy visible-grind table indexing

PROJECT_ID: PC-BRANCH-CHAPEL-UKRAINIAN  
Base HEAD: a6de3584baf85dd0547d47b0cb88f52247e8a68e  
Status: CLOSED_EXPECTED_RED

## Canonical source and derivation

The project sequence maps Stage 14 to DISCOVERY 07 and Stage 15 to PATCH 07. The original implementation source specifies eleven visible-grind rows and retains direct grind indexes 1..11; the Patch07 instruction requires a sentinel row at index 0 while keeping the real grind rows at indexes 1..11.

The pre-patch historical table is therefore represented explicitly as eleven rows at indexes 0..10, while the legacy loop continues to request indexes 1..11. To retain evidence without terminating on an uncontrolled array-bounds exception, the adapter records index 11 as missing. This is the selected measurable operationalization of the original sentinel requirement; it does not claim a separate historical runtime binary.

## Legacy contract

For one visible drop at i=1:

1. Obtain p1, p3 and p7 through the accepted Stage13 `priorPatch` route. Their slots are 0, -2 and -6, mapping to hidden values 1, 3 and 7.
2. Compute the base value using the five fields of corrected Patch04 stone 1, the accepted work counts, p1 + 3*p3 + 5*p7 + i, then SAVE.
3. Preserve the eleven-row grind table at indexes 0..10 and the legacy direct loop indexes g=1..11.
4. Grinds 1..10 read rows 2..11 (a one-row shift). Grind 11 has no table row and returns missing. No sentinel is inserted in Discovery07.

The real route is `makeDiscovery07Context -> Discovery07Dispatcher -> legacyVisibleDrop`, after Stage13 Patch06. The stage probes i=1 only; it does not build the 46-drop timeline, bowl order, or later sauce stages.

## Acceptance gate

- Chapel 2.10.0; compile timeout 240 s; Native timeout 60 s; VM cap 4 GiB.
- Four fixed day pairs: (F,F+1), (F+2,F-3), (F+12345,F+67890), (F,F), where F=-15055671.
- Stage1–13 regression steps and canonical names lock pass on the exact source HEAD.
- All three prior reads use Stage13 mapping; Stage12 missing slots 0,-2,-6 remain unchanged.
- Exactly 40/40 intermediate grind values match the independently recomputed shifted legacy sequence and differ from the corresponding normative grind values.
- Exactly 4/4 cases miss grind index 11; no case completes all 11 grinds.
- Independent Python audit recomputes stone rows, hidden values, base values, shifted grind sequence and normative sequence without importing Chapel code or fixtures.
- Native exit 1 is expected only after the exact expected-red marker; runner exit 0; source HEAD/tree, compiler, logs, differential output, exit codes and SHA-256 manifest retained.
- Production modules do not import `NormativeOracle`; Stage12 `legacyPrior` remains visible-only.

## Boundaries

Stage14 adds only DISCOVERY07 / the legacy visible-grind indexing route. It does not add the index-0 sentinel; that is Stage15 PATCH07. It does not build the 46 visible drops, implement permutation/rank, or touch bowls. No main, merge, release, or canonical-name changes.


## Attempt 1 adjudication

Run 47507824466 on HEAD dc3c81475fbd98a10d7cc26b43adf663f9f7b6a4 completed FAILURE before Native execution. The precise compile error was an undeclared test-only type `HiddenWorkCounts` at test line 38. Artifact 15927687435 SHA256 `2471b2f9c0ca8d8c9be52e87888c20bf6960f0a4da9ff452f3426f929124aaac`; ZIP CRC PASS; manifest 5/5; Chapel 2.10.0; runner exit 1; Native NOT_RUN. This is a harness compile defect, not an expected-red result. The test now imports `HiddenWorkCounts` explicitly from `LegacyHiddenDrops`. Stage14 remains IMPLEMENTED_CI_PENDING.


## Acceptance evidence

Exact code HEAD `7e450250136623767ed1e7b33f3821e505741727`; tree `ce316e073565c47b9e9e9dccd7cfdaab2845378a`; run `47508270573`. Native job `145637429332` completed the Stage1–14 execution steps successfully; Stage14 execution step and evidence-upload step both COMPLETED/SUCCESS. Verify job `145637429348` and GMP research job `145637429168` completed SUCCESS. The Native job remained IN_PROGRESS on later research-only steps at adjudication time; this does not change the completed Stage14 step.

Stage14 Native: Chapel 2.10.0; 72 checks; Native exit 1 with the exact expected-red marker; runner exit 0. Independent Python audit: 40/40 shifted grind values, 4/4 missing index-11 lookups, 0/4 complete visible drops. Canonical names lock, production-oracle isolation and Stage12 LegacyPrior preservation PASS.

Artifact `15927459042`, SHA256 `792368f70ac1418bfa41c9ab13dddcd88a57cc25d906df7fab4da2263d46227c`; ZIP CRC PASS; manifest 7/7. Stage14 is CLOSED_EXPECTED_RED. Stage15 PATCH07 is the next stage.
