# Stage15 / PATCH07 final acceptance — 2026-12-04

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
BRANCH=Rust+Azərbaycan-dili
ACCEPTANCE_PARENT_SHA=b07354a06b37fc693832e519ec6ffd4399c7835e
REPAIR_BASE_SHA=5da842fed44f2309f4ac2144ed4b447834d5e93d
REPAIR_COMMIT_SHA=b07354a06b37fc693832e519ec6ffd4399c7835e
OWNER_AUTHORIZATION=2026-12-02_STAGE15_THROUGH_STAGE55
STAGE14=FINAL_ACCEPTED
STAGE15=FINAL_ACCEPTED
LAST_COMPLETED_STAGE=15
EXPECTED_REPOSITORY_STATE=PATCH07_STAGE15_ACCEPTED_READY_STAGE16
NEXT=STAGE16_CONTRACT_RECOVERY_ONLY
NO_MAIN=YES
NO_MERGE=YES
NO_RELEASE=YES
NO_MANUAL_DISPATCH=YES

## Scope and implementation review

Stage15 PATCH07 implements the approved sentinel-backed direct index: physical slot 0 is GrindRow(0,0,0,0,255), real ordinals 1..11 map to physical slots 1..11, and ordinals 0, 12 and usize::MAX are rejected. The legacy DISCOVERY07 lookup and its raw observation remain unchanged; PATCH07 adds a separate observation, validates the Stage14 predecessor and duplicate-application state, and preserves atomicity on invalid context. No full visible-drop builder or Stage16 implementation is included.

The Stage15 implementation was introduced in b75c09f065ef0dadfdc582bfa030f0037f9fd617. The only later Stage15 source change, fcb8c7b48a3b89fa6786e90822ea6b44cf8cb765, is the exact libtest sentinel-prefix parsing correction in the independent oracle. The transition commit 5da842fed44f2309f4ac2144ed4b447834d5e93d changed only DEVELOPMENT_STAGE.md and its transition audit. The repair commit b07354a06b37fc693832e519ec6ffd4399c7835e is one commit ahead of 5da842f (behind=0): ten Stage04–13 workflow YAML files plus the repair audit only. It changes no Rust source, tests, Stage14/15 workflow, Stage15 oracle, or stage metadata. Stage14 and Stage15 source/workflow therefore remain byte-identical through the repair.

## Exact transition-SHA Native evidence

| Gate | Run / Job | Artifact | Size | ZIP SHA-256 |
|---|---|---|---:|---|
| Stage14 DISCOVERY07 | 47277370696 / 144854293522 | 15813163613 | 2538 | af6b6af6ca85753edb3b94aeb93feca414ed68b5fbfc08b43d1c0edf02cf803e |
| Stage15 PATCH07 | 47277370740 / 144854292662 | 15814401161 | 1818 | 31a1cd4b27d923f56304394e8fd7163f93be8e48c0afe8cfe5c9c0d0b2bfec5b |
| Canonical Names Lock | 47277370651 / 144854291868 | none | — | — |

All three runs and jobs are completed/success. All three decoded logs contain the exact transition SHA 5da842fed44f2309f4ac2144ed4b447834d5e93d and the exact branch checkout. Stage14 artifact: CRC clean, identity exact, exit 0, Native 2/0, independent differential 11/11, strict RED witness exit 101, oracle ROWS=11 SHIFTED=10 MISSING=1 DIVERGENCE=11, closure ACCEPTED. Stage15 artifact: CRC clean, identity exact, exit 0, Native 2/0, differential 11/11, oracle ROWS=11 SENTINEL=1 LEGACY_SHIFTED=10 LEGACY_MISSING=1 CORRECTED=11. The Stage15 runner intentionally reports CLOSURE=NOT_CLAIMED while the repository state is pending; final closure is adjudicated below rather than copied from that field.

## Independent oracle replay

The downloaded Stage14 and Stage15 raw outputs were independently replayed using a separately written trial-division prime generator, not the repository sieve or oracle code. Stage14: 43/43 assertions, ten shifted legacy rows and one missing row. Stage15: 54/54 assertions, exact sentinel [0,0,0,0,255], all eleven corrected rows and index tags correct, ten shifted legacy rows and one missing row. The Stage15 replay was run against both the earlier exact candidate artifact (source SHA fcb8c7b48a3b89fa6786e90822ea6b44cf8cb765; run 47276898151/job 144852731962/artifact 15812853589) and the transition-SHA artifact; both passed 54/54. The candidate artifact is 1819 bytes, SHA-256 7b821bc0ae63cf67729652de220491243588658082cbd8b7dd8c414416d4108c, CRC clean, exact identity and exit 0.

## Post-repair exact-HEAD regression evidence

Branch ref and every decoded workflow log identify exact HEAD b07354a06b37fc693832e519ec6ffd4399c7835e. All 11 automatic jobs below are completed/success; every job step is completed/success, including exact-SHA checkout. Every downloaded ZIP was independently hashed, size-checked and CRC-tested; every archive contains the exact PROJECT_ID and SHA and exit.txt=0. Upload digest, API size and local bytes match.

| Gate | Run / Job | Artifact | Size | ZIP SHA-256 |
|---|---|---|---:|---|
| Stage04 | 47277629097 / 144855145816 | 15814311929 | 109772 | 93629efa8e6880168d254d1bd7ceea49c9b0729b4ec199dccf99cc77882de5ba |
| Stage05 | 47277629207 / 144855145676 | 15814133777 | 93704 | 35d2dc35b4fcf1de54f7f46a4fefe0cded3d6bc8fea7bf2a3a1e92d112b48dfa |
| Stage06 | 47277629101 / 144855145346 | 15814228520 | 94145 | e035e04935ca0dda4b68145bb0fa776c433391babbeeb9f820da8baf6550f8d3 |
| Stage07 | 47277629091 / 144855145274 | 15814480134 | 94112 | d10b979ffc4aa1ec755d808460998c3d4eaff8bd53e8e92ebcc5d3b75407e579 |
| Stage08 | 47277629151 / 144855145611 | 15814450257 | 94633 | b4a88b9a2aca7515a3d4fd90439034bf55c4aa3c6f35ba3f1b7af77c70434fae |
| Stage09 | 47277629106 / 144855145653 | 15814231839 | 94824 | 958456d9daff872dee0eeeafddc01fd73498213500642d6ffa049a51f1aab149 |
| Stage10 | 47277629104 / 144855145418 | 15813572999 | 95850 | f5fc4009a7e4899b28d3484d1ce9e6f543eedde852979d252c4f39a30de38793 |
| Stage11 | 47277629163 / 144855145652 | 15813974100 | 96226 | 35923dcf26631c242c2aaa32f75ea4ae2cf99e632cd92b9b5b770089186148ed |
| Stage12 | 47277629293 / 144855146272 | 15813119038 | 21948 | de5005e16c1bc90c00def0653dca389d6f1e76124c45eafa104fcc4dcb6b6d02 |
| Stage13 | 47277629166 / 144855145699 | 15814445533 | 21170 | fe1195688b1aed8735df447ef95e9f10dae3776714e6733bf8370bd981e6dbc2 |
| Canonical Names Lock | 47277629176 / 144855145729 | none | — | — |

Stage04's post-repair gate reports whole-stage evidence consistency PASS; its artifact explicitly retains HISTORICAL_RUST_RED=NOT_PROVEN, so no historical RED claim is made. The remaining Stage05–13 Native/oracle/strict-RED results are recorded in their exact artifacts; their job success is regression evidence, not a new claim that each historical stage was re-accepted.

The ten Stage04–13 automatic regression runs on transition SHA 5da842f that failed the misplaced successor scope gate are preserved, with exact-SHA logs. No manual dispatch or rerun on that SHA occurred. The repair moved the Stage15 successor clauses to the outer stage chain; all ten corresponding gates now pass on exact repaired HEAD.

## Acceptance decision

Stage14 remains FINAL_ACCEPTED. Stage15's approved scope, Native test, differential/oracle, sentinel, boundary/atomicity controls, exact transition-SHA artifact, independent 54/54 replay, and all post-repair Stage04–13 plus Names Lock regressions have passed. The only runner-side NOT_CLAIMED value was the intentional pending-state label; it is not a failed test. Stage15 is therefore FINAL_ACCEPTED, 15/15. This acceptance does not authorize Stage16 code in this commit, main, merge, or release.
