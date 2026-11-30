# Stage14 / DISCOVERY07 — native evidence and exact successor-gate transition

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
BRANCH=Rust+Azərbaycan-dili
EVIDENCE_SHA=487861fe99d9d1f152b4ab043d4386af9e09a7fd
STAGE13=FINAL_ACCEPTED_13_OF_13
STAGE14=DISCOVERY07_NATIVE_AND_ORACLE_PASS_STRICT_RED_CONFIRMED_PENDING_SUCCESSOR_GATE_CI
OWNER_AUTHORIZATION=2026-11-30_REMOVE_HOLD_NO_STAGE14
NATIVE=PASS
DIFFERENTIAL=PASS
STRICT_RED=CONFIRMED_EXIT_101
STAGE14_CLOSURE=NOT_CLAIMED_PENDING_SUCCESSOR_GATE_CI
NO_STAGE15=YES
NO_MAIN_MERGE_RELEASE=YES

## Exact branch and commit

The live branch Rust+Azərbaycan-dili resolved to EVIDENCE_SHA. Commit 487861fe99d9d1f152b4ab043d4386af9e09a7fd is a formatting-only repair to src/discovery07_grind_probe.rs (one file, +4/-1); it preserves the DISCOVERY07 implementation. The prior rustfmt failure was on the parent candidate and did not execute Native. The branch was not force-updated.

## Completed automatic push runs on the exact evidence SHA

All 15 listed runs have event=push, head_branch=Rust+Azərbaycan-dili, head_sha=EVIDENCE_SHA, status=completed, conclusion=success. Every returned job is completed/success. The decoded logs confirm checkout of EVIDENCE_SHA for the native workflows and for Canonical Names Lock. No manual dispatch or duplicate run was issued.

| Workflow | Run | Job | Artifact |
|---|---:|---:|---|
| Stage12 DISCOVERY06 | 46505978048 | 142156200591 | 15420571582 |
| Stage02 DISCOVERY01 | 46505977884 | 142156199748 | 15418529888 |
| Stage05 PATCH02 | 46505978135 | 142156201360 | 15420192248 |
| Stage13 PATCH06 | 46505977913 | 142156200124 | 15420596549 |
| Stage14 DISCOVERY07 | 46505978184 | 142156200401 | 15420946148 |
| Stage06 DISCOVERY03 | 46505977915 | 142156200133 | 15420057344 |
| Stage11 PATCH05 | 46505978088 | 142156201271 | 15418794300 |
| Stage10 DISCOVERY05 | 46505978074 | 142156200686 | 15420761727 |
| Stage08 DISCOVERY04 | 46505978067 | 142156200868 | 15420307084 |
| Stage04 DISCOVERY02 | 46505978149 | 142156200673 | 15421151071 |
| Stage07 PATCH03 | 46505978185 | 142156201826 | 15420666519 |
| Stage03 PATCH01 | 46505978223 | 142156201835 | 15420781768 |
| Stage09 PATCH04 | 46505977958 | 142156200089 | 15420501745 |
| Stage01 Native | 46505978111 | 142156200871 | none published |
| Canonical Names Lock | 46505978092 | 142156202200 | none published |

## Independent ZIP verification

For all 13 published artifacts, downloaded byte size equals the GitHub artifact metadata size; SHA-256 equals the digest printed by the upload log; every archive passes ZIP testzip; every entry CRC is valid; and sha.txt contains the exact PROJECT_ID and EVIDENCE_SHA. Every root exit.txt is 0. Strict historical RED witnesses use separate exit files with expected exit 101.

| Stage | Bytes | SHA-256 | CRC | Root exit | Strict RED exit |
|---|---:|---|---:|---:|---|
| 02 | 93441 | f1092f2d455e94ce2ff609e7c776e3d0b0133bba842bdbc183c8b690c29c61ab | 6/6 | 0 | — |
| 03 | 93420 | 828794b583d517533304bad625ec63fb7c638712d366a71acc78ff736f38b088 | 6/6 | 0 | — |
| 04 | 109404 | 690a7079ac24724c96eb8d3f3c3ce1b5f9b5d47f25f6391440a335196bc7fc83 | 21/21 | 0 | — |
| 05 | 93512 | 10370c93317668431214cca72d97b53f7529530f5f6fd67728beb446b15bc6a6 | 6/6 | 0 | — |
| 06 | 93932 | 2ce4205b5360fb059a239884c5ef0f76b4d6a1656f36d363e231ce87fd758ef0 | 8/8 | 0 | — |
| 07 | 93864 | c72317f4850b2b8a77e57f43bd2e33f95931b8a201c9d3542bfbc5adfc96fad2 | 8/8 | 0 | — |
| 08 | 94404 | b1bdf18cee91e1e9b7c5d3096ab03bc690a641026c30b20c4ab3fcd25513e58d | 10/10 | 0 | — |
| 09 | 94649 | f9d94d73555666bfca7891624771188d3094c8e75f591af08ca3107ab841be04 | 11/11 | 0 | — |
| 10 | 95568 | 532fe09da9a11811e0b8c2a972970e193555baa558e71e9218ee6fe674c66d00 | 14/14 | 0 | 101 |
| 11 | 95984 | 0f3c95a1f2e8a1898ac8bd3e0fbcb66bbf55156d05f651da63ee6a8ea99e2769 | 16/16 | 0 | 101 (Stage10 witness) |
| 12 | 21949 | 430b508b588aa13150114dd692390d39f8af53771775787dedab973863531436 | 11/11 | 0 | 101 (Stage10 and Stage12 witnesses) |
| 13 | 21168 | de4fbe9c9a1083ef519fb734db811dc917bcc9031697af3d493fb25ebbfbed21 | 11/11 | 0 | 101 (Stage10 and Stage12 witnesses) |
| 14 | 2544 | 417eafc70f5a05168dea6f2310efdbf10b989b309eca6bb8f1e575635ff28788 | 9/9 | 0 | 101 |

Stage01 and Canonical Names Lock publish no artifact in their workflows; their completed jobs and decoded logs were checked. Stage01's checkout log prints EVIDENCE_SHA and its Rust test suites pass. Canonical Names Lock checks the locked file hashes and its verify step succeeds.

Stage04's artifact includes STAGE04_WHOLE_STAGE_EVIDENCE_CONSISTENCY=PASS and final STAGE04_CLOSURE=ACCEPTED. Stage12 and Stage13 native/oracle regressions pass; their strict historical RED witnesses exit 101 as expected. No predecessor gate was weakened.

## Stage14 exact native and differential result

Run 46505978184 / job 142156200401 checked the exact branch and SHA, ran cargo fmt --all -- --check, then ran tests/stage14_discovery07_grind.rs. The normal test command exited 0: 2 passed, 0 failed, 1 ignored (the strict RED witness, intentionally run separately).

The raw 11 observations are:

| Ordinal | Physical index | Observed row |
|---:|---:|---|
| 1 | 1 | 5,7,11,13,1 |
| 2 | 2 | 7,11,13,17,2 |
| 3 | 3 | 11,13,17,19,3 |
| 4 | 4 | 13,17,19,23,4 |
| 5 | 5 | 17,19,23,29,0 |
| 6 | 6 | 19,23,29,31,1 |
| 7 | 7 | 23,29,31,37,2 |
| 8 | 8 | 29,31,37,41,3 |
| 9 | 9 | 31,37,41,43,4 |
| 10 | 10 | 37,41,43,47,0 |
| 11 | 11 | MISSING |

The independently authored Python oracle derives the prime sequence and cyclic stone code from the canonical rule; it does not import Rust fixtures or implementation. It reports exactly STAGE14_DISCOVERY07_ORACLE=PASS ROWS=11 SHIFTED=10 MISSING=1 DIVERGENCE=11. Ten rows equal the next normative ordinal and the eleventh is absent.

The separately executed named witness stage14_strict_red_first_grind exits 101. The log contains the exact assertion label STAGE14 strict normative grind assertion and FAILED test name. The first observed row is GrindRow(5,7,11,13,1); the normative first row is GrindRow(3,5,7,11,0). This is the expected discovery RED, not a Native failure. The artifact's root exit.txt is 0 and strict_red_exit.txt is 101.

## Scope and transition

The candidate remains a bounded DISCOVERY07 successor after PATCH06. It rejects ordinals 0, 12 and usize::MAX, missing predecessor and duplicate application without mutation. It does not implement the full five-field calendar route, sentinel, corrected lookup, visible-drop builder, historical Rust evidence, or Stage15.

The next commit changes only DEVELOPMENT_STAGE.md and workflow metadata gates. It adds the exact Stage14 state to the existing Stage04–Stage13 successor chains without altering their prior stage branches. Stage14's own workflow will accept exactly the Stage14 pending state or the Stage14 accepted state and will emit CLOSURE=NOT_CLAIMED while pending, CLOSURE=ACCEPTED only when LAST_COMPLETED_STAGE=14. The first metadata transition is pending (CURRENT_STAGE=14, LAST_COMPLETED_STAGE=13). Automatic push CI on that new SHA must pass before the separate acceptance transition to 14/14.

No source algorithm, main, merge, release, or Stage15 change is included.

## Pending-state CI defect and isolated repair

On pending-gate SHA 32ae71222b1e42ab3c17144bef17ea6b2a660179, 12 automatic push runs were created. Eleven completed successfully; Stage04 run 46529264404 / job 142238527660 failed only at the final "Verify whole-Stage04 completion evidence consistency" step. The earlier Stage04 identity, rustfmt, TSV protocol, historical source eligibility, callability controls, bounded Native/regression tests, Python-Rust differential, reconstruction-substitution checks and the 23-test self-test all passed.

Failed-run artifact 15431385758: 109213 bytes, SHA-256 fd1fd28e8be061a527f872ae8a671799a9bf10c548011c26c9c078b18dd23f80, CRC 21/21, exact PROJECT_ID and SHA=32ae71222b1e42ab3c17144bef17ea6b2a660179. Root exit.txt=0. stage04_whole_stage_candidate.json returned closure_candidate=false and reason "Stage04 provenance or enumerated successor state invalid"; result.txt retained STAGE04_CLOSURE=NOT_CLAIMED.

The cause was confirmed in tools/stage04_whole_stage_acceptance.py: supported_stage_state enumerated states only through Stage13. It had no exact Stage14 pending or accepted tuple. The 23 self-tests did not include Stage14, so the gap escaped the self-test while the live pending state correctly failed closed.

This repair adds exact Stage14 pending and accepted states, three tests (pending, accepted, and six invalid combinations), and changes the workflow's self-test count from 23 to 26. Existing Stage04–Stage13 state predicates and tests are preserved. DEVELOPMENT_STAGE.md receives only a non-semantic validator-revision comment to trigger the complete automatic successor workflow set on the repair SHA. No algorithm, stage counters, Stage15, main, merge, or release change is made.
