# Stage38 — DISCOVERY19: bounded boundary-envelope stress

**Status:** ACCEPTED_BOUNDED  
**Date:** 2026-12-07  
**Exact tested HEAD:** `404b193565bef86b1821efee27dad620ad32bc97`  
**Branch:** `Object-Pascal+Português`

## Native execution and artifact

- Run: `47895793246`
- Job: `146897864338`
- FPC: 3.2.2
- Native compile/run: exit 0 / exit 0
- Artifact: `16095735163`, 2,546 bytes
- ZIP SHA-256: `fcbe0c8048e0120a165d2541f65fdba7fbf50faf7ae24f599ba4e47572e5e6b2`
- ZIP CRC: 8/8; manifest: 7/7
- `actual.tsv` SHA-256: `31ae8744fd98246dce3bb7136bf18d199931187a94c2753ccb60501f442e791b`
- `oracle.log` SHA-256: `b21ac0bab4bf37e163abf340b2692765292ec18165d5249f1c3eb52c35f16301`
- `runtime.log` is empty. The compiler emitted 10 managed-type warnings; no compile or runtime failure was reported.

The artifact source receipt pins HEAD `404b193565bef86b1821efee27dad620ad32bc97`, tree `381a691a69416be5eb3c3107de1347ccdb0e3a0b`, parent `568851e6fcfec150c411ef7696d710a062a5dcb3`. The parent-to-HEAD comparison is exactly one commit; the current branch HEAD readback equals the tested SHA.

## Nine Native cases

Fixed calculation day: `C=-15055671`. Stress gate indices: `K∈{-768,0,768}`. For each K, targets are the gate day plus `δ∈{-1,0,+1}`.

| Case | K | δ | Target day | Year | Opening gate (index/day) | Closing gate (index/day) | Steps | Direction |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | -768 | -1 | -15441425 | 4909 | -777 / -15446473 | -768 / -15441424 | 91 | previous |
| 2 | -768 | 0 | -15441424 | 4909 | -777 / -15446473 | -768 / -15441424 | 91 | previous |
| 3 | -768 | +1 | -15441423 | 4910 | -768 / -15441424 | -760 / -15436809 | 90 | previous |
| 4 | 0 | -1 | -15055672 | 5000 | -4 / -15057703 | 4 / -15053459 | 0 | anchor |
| 5 | 0 | 0 | -15055671 | 5000 | -4 / -15057703 | 4 / -15053459 | 0 | anchor |
| 6 | 0 | +1 | -15055670 | 5000 | -4 / -15057703 | 4 / -15053459 | 0 | anchor |
| 7 | 768 | -1 | -14657054 | 5088 | 761 / -14659422 | 768 / -14657053 | 88 | next |
| 8 | 768 | 0 | -14657053 | 5088 | 761 / -14659422 | 768 / -14657053 | 88 | next |
| 9 | 768 | +1 | -14657052 | 5089 | 768 / -14657053 | 774 / -14653577 | 89 | next |

Summary: 9/9 passed; 265 forward transitions; 272 backward transitions; maximum 91 transitions. The requested stress envelope is met: maximum observed steps is greater than 64 and no greater than 128.

## Independent oracle and bound

The production `LocateYear` result was compared against an explicit stepwise walk from `Year5000` using only production `NextYear`/`PreviousYear`. The walk and locator agreed for year number, opening/closing gate indices and days, candidate count, candidate-array length, rank, question day and selector seal.

The branch-owned independent Pascal `TNormativeCalendar.LocateYear` and its exact gate cache independently agreed on the year and both boundary gates for all nine cases. The Python source/TSV verifier passed its static-source, envelope and output checks. The old `/365` jump estimate remains telemetry only; its six non-anchor mismatches are not authoritative failures.

The Year5000 anchor is `(-4,4)`. The gate-index envelope is `[-4096,4096]), and every candidate year pair has at least six gate intervals. The largest distance from the anchor boundary to the envelope is `4096-4=4092` intervals in either direction. Therefore:

`floor(4092/6)=682 < MAX_YEAR_STEPS=1024`.

This proves the 1,024-step guard is sufficient for successful walks wholly inside the bounded envelope; it is not a success guarantee outside that domain.

## Source and regression audit

The six locked source blobs in the artifact were independently fetched from the tested commit and matched: production `Stage33YearSelection.pas` and `Stage33YearLimitPatch.pas`, independent `NormativeCalendarOracle.pas` and `NormativeOracle.pas`, the Stage38 Pascal probe and Python verifier.

The tested commit changes five QA/docs/workflow paths only. No production `src/` file changed.

Prior and current-HEAD regression evidence:

- Stage32 current-source regression: run `47884810949`, job `146858893800`, artifact `16090305003`, SHA-256 `15587a99a03336242bb7f131a14c8bf6130828ddd7d3d0288e81fcca0807ea05`. Stage30: 568/568; Stage31: 139/139; Stage32 strict FNV64 overflow remains its documented expected-red condition, with the FNV microprobe and oracle mismatch count 0.
- Stage35 current-source regression: run `47884810953`, job `146858893431`, artifact `16089118029`, SHA-256 `37b3065c976e67a9045b65f746436b9dcab7690bb4d36ac2731698e83fc04c9d`. Stage35 integration: 2,042 checks; selector discovery: 746 ordered candidates, 99 tie runs, zero differences.
- Stage36: run `47883901612`, job `146855663825`, artifact `16089520716`, SHA-256 `8eea32b5c90a71a23ffea5e7f1606158df3c3bbc125bf1f7a7c7aa2c91f96a2d`; 12/12 cases passed.
- Stage37: run `47883901642`, job `146855664760`, artifact `16089311675`, SHA-256 `21d9770ae691b1385d59cd01bfaefe72f4c7f6458c705d503bdbfe138dff49a0`; 15/15 cases passed, including the `(-4,4)` anchor.
- Current tested SHA regressions: Stage27 run `47895793088`/job `146897863762`, artifact `16093522730`, ZIP SHA-256 `16864f13d106ae72b3cac1f4ff8e89657bfa603eb3f02f3ec62273c73c1b2e98`; Stage01 run `47895793063`/job `146897864145`, artifact `16093847188`, ZIP SHA-256 `8b0fc29f26c582fbac0850737c2dbf6f15003f815b6debce079589ae210fd1d6`; Stage03 run `47895793058`/job `146897864344`, artifact `16095205287`, ZIP SHA-256 `8c55df361ba63f74d7cd5bfe99cf889fc314aa21bb27cb2f4ad227be79c600a3`; Stage02 run `47895793082`/job `146897864756`, artifact `16094520817`, ZIP SHA-256 `618b59f6c25c7db98ec73e79e19ab406003d1360927cfb4caa92835509884d61`; Names Lock run `47895793105`/job `146897864700`. All five jobs completed successfully on the tested SHA; the four ZIPs independently matched their logged SHA-256 and passed CRC checks. Names Lock correctly has no artifact.

The earlier Stage38 run `47888214075` failed at the QA anchor assertion before emitting case rows. That failure was not counted as a production failure and was not repeated on the same SHA; the corrected QA commit changed the anchor to the independently verified `(-4,4)`.

## Scope and next stage

Stage38 is accepted as a bounded QA/discovery stage only. It does not claim full CalendarDate implementation and makes no production-code change. No main/merge/release was performed.

The next canonical stage is Stage39 / PATCH19: retain a map keyed only by `year.number`, but allow a cache hit only when the exact calculation-day fingerprint, opening gate and closing gate all match; otherwise return MISS. The cached value must be immutable and access thread-safe. Stage39 must be accepted before Stage40; no main/merge/release.
