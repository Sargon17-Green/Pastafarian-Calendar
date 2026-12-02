# Stage10 — Discovery05 preflight (not implementation or acceptance)
PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH
Date: 2026-12-02
Verified parent: 751908428aac68a5bff86bf4cb1534d302d966e0
Stage09 accepted tested SHA: 62427089dcff5132eda703a8a8aaf1561c746528.
Original canonical 06-implementation-prompt.md (2026-08-26), library file_000000003bf881f5bee252b1c10017c9, lines 347–369 (discovery/patch separation), 693–701 (Patch05), 961–966 (stage sequence), 1841–1898 (normative hidden drops), 3544–3604 (legacy reversed storage and eventual patch).
Live DEVELOPMENT_STAGE.md confirms LAST_COMPLETED_STAGE=9 and PATCH04_ACCEPTED_NATIVE. Live src/patch04_stones.f90 blob ed67d91816f7ebcd26d8c409fec4d62026247288 exports savePatch and getStoneTableThroughLegacyBuilder; test/STAGE09_PATCH04_ACCEPTANCE.md blob fa8a07c5927da0d67cd3e80f8e3bf414ff6331ed records accepted Native evidence. Historical acceptance is not a new Native run.
 
## Scope and measurable contract
Stage10 introduces/exposes the actual reversed legacy storage (hidden7,...,hidden1), with the uncorrected direct 1-based reader; Stage11 alone adds index translation 8-k without reversing storage. Preserve reversed coefficient catalog as specified in appendix; distinguish coefficient lookup needed to generate correct hidden identities from the intentionally wrong direct reader. Do not introduce the future authoritative hiddenByNearness translator or Patch06 history handling in Stage10. Never substitute an oracle output for actual production output.
Input: five nonnegative exact counts (action,target,distance,connection,direction), positive stone rows 1..7 from accepted Stage09 builder. Isolated fixtures are synthetic tuples, not claimed valid full dates. Output: seven physical raw slots and seven direct-read values; normative expectation is near-first k=1..7. For k=4 raw and expected match; for asymmetric inputs every other slot is expected RED. Native must demonstrate actual raw storage equals reverse of independent near-first values and actual direct read equals raw, not manufactured red labels.
M=2^127-1; normative SAVE(x)=((x-1) mod M)+1. For k=1..7 initialize x=SAVE(action+a*target+b*distance+c*connection+d*direction+sum(stones[k])); coefficients near-first are (3,4,6,8),(5,7,10,12),(7,10,14,16),(9,13,18,20),(11,16,22,24),(13,19,26,28),(15,22,30,32). For g=1..7 x=SAVE(x*x+3*x+stones[k,1+((g-1) mod 5)]+g). Canonical oracle calculates near-first directly; independent integer arithmetic, no cross-branch imports or fixture.
 
## Precomputed frozen anchors
The following were evaluated by JS BigInt directly from normative equations, starting stone row (17,29,43,71,101) and applying simultaneous Stage09 equations, not by executing Fortran. All three cases have seven distinct near values, six predicted RED and one predicted MATCH (18/21 RED, 3/21 MATCH). Counts and values in decimal; each row lists near-first then physical raw-first.
```text
case 1: counts=1,1,1,1,1
near=34015777145935519754652691106231511819,585069674461541535398415644144226425,7205679893249093138103514992811237954,92104979006173623312215138233716304771,101227750310496807537515929955734163737,76924422440954573374562274399442206328,68442471034451437728174950392635839179
raw=68442471034451437728174950392635839179,76924422440954573374562274399442206328,101227750310496807537515929955734163737,92104979006173623312215138233716304771,7205679893249093138103514992811237954,585069674461541535398415644144226425,34015777145935519754652691106231511819
case 2: counts=3,5,7,11,13
near=103707341126151553192972190534862003935,164928463549524674192400653563518103963,161173652204428286902991763409978548176,57377816860273687368956247278783710043,98160939019247284568652958800103400223,163845307921303768235703793249710526842,99067107598116032713535956766602418619
raw=99067107598116032713535956766602418619,163845307921303768235703793249710526842,98160939019247284568652958800103400223,57377816860273687368956247278783710043,161173652204428286902991763409978548176,164928463549524674192400653563518103963,103707341126151553192972190534862003935
case 3: counts=170141183460469231731687303715884105727,170141183460469231731687303715884105726,1,2,3
near=85742293372198355516660096410921573983,46632031261529318594309528155009252811,49060841964455404309927888806248358180,160819603378139453362280268700971930205,50013947593904765102726382305717494754,159305557795364865626149818107814234313,159713014440913753766406640034330332937
raw=159713014440913753766406640034330332937,159305557795364865626149818107814234313,50013947593904765102726382305717494754,160819603378139453362280268700971930205,49060841964455404309927888806248358180,46632031261529318594309528155009252811,85742293372198355516660096410921573983
```
 
## Native acceptance plan
Implement isolated Fortran discovery module/probe and independently authored arbitrary-precision Python checker, with exact SHA checkout, captured raw values and direct-reader values, repeated deterministic call, changed-input isolation, all seven slot boundaries, SAVE boundary vector above, source hash receipts, manifest, compile/native/oracle exit statuses, 1 GiB/30s process bound and workflow timeout. Assert all 21 raw and all 21 direct-read values equal predicted raw; all 21 normative values match independent oracle; 18 RED / 3 MATCH. Preserve Stage09 source and historical acceptance and earlier regressions; run existing canonical gates on new source via automatic push once; no duplicate dispatch. Stage10 acceptance requires completed exact-SHA logs/artifact plus canonical regression gates, and is observation only. No Stage11/main/merge/release. This preflight contains predictions only: Native and CI NOT_RUN; DEVELOPMENT_STAGE remains 9. 
