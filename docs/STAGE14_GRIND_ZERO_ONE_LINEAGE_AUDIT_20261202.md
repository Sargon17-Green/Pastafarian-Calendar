# Stage14 DISCOVERY07 — bounded Object Pascal lineage audit (2026-12-02)

PROJECT_ID: PC-BRANCH-OBJECT-PASCAL-PORTUGUESE
Base HEAD: 5083516520a1b6e05f89512a2380c5eff68a9078; Stage13 accepted tested SHA 30404198b7edf58bbf70c7471d446cd03a381c76. No acceptance change.
Canonical plan: 0c2bad7393f4d66b77f884520f8ab6f5025feedd:docs/CALENDAR_55_STAGES.csv; normative README 56bc4173aae4975ded019ef5ab5a36249f1424df section G, as pinned by preflight.
Compare 453e3614f28e9ce2158582a17277ae7ee12f34f9...5083516520a1b6e05f89512a2380c5eff68a9078: 85 ahead, 0 behind; only changed production src paths are BigInt.pas, PastafariCalendar.pas, Stage02WorkCounts.pas.

## Read-only evidence
Inspected src/PastafariCalendar.pas at these exact revisions (commit / blob / lines):
- 453e3614f28e9ce2158582a17277ae7ee12f34f9 and dd3e5f2b84e16c5232ad42d0486e9642622564dc / 26d724397daf131bc320e13d72214ea13dd19059 / 44
- 18f9650c27593ccd99b4a2b9b22ca9df8477b918 / bdc5baa8fafb4886ac7a72e9169b1c33b5094eb3 / 52
- b2d1cc1272902471ef6a78c037cf46c37eb24b2a / 7003d96b21d208bd4642c5292ed80b2f431c316b / 90
- 523565c08a5f319549b71566155cb404b7723f7a / eef674064d148fe2709f6313eead92f843819cb9 / 83
- a4e47ee359031412f6dd93676c82524d4c207efa / 96186bc7bfec4b0ade71f7c885eba0b19b6afeca / 126
- 8753406f4999464421fe60e0ea927f97143c6dbd / 0ee8281292cceb9e56d1e0cb06d66a39da7ac444 / 123
- eb72c74337940822b550d9d48e5908261c8555db / 5b8c05554aa12359cde74de4eb66d50539d87c4e / 143
- 30404198b7edf58bbf70c7471d446cd03a381c76 and base HEAD / 9bd3bd553e22497fe5874866e5fc306b2aa66e43 / 141

Production progression: bootstrap, work counts, stones, hidden drop history, prior history read. No visible-grind routine in the inspected revisions. MonsterBootstrap.pas at HEAD blob 766d22f199e57b0fcd1928dea182f72adc019d1a contains bootstrap/dispatch/metrics; Stage02WorkCounts.pas blob b0f270facf5e1efa4fc7d800a8d8585943e08b34 contains day/work counts. Neither contains a visible grind.
test/NormativeOracle.pas at oldest inspected commit and HEAD has identical blob cccddafdf05bc2eb409b060e6f873331b9e24d49: line 93 VISIBLE_GRINDS array[1..11,1..5]; lines 247-255 G=1..11 and all coefficient/stone reads VISIBLE_GRINDS[G,*]. This is a consistent one-based table and test-only path, not an off-by-one defect. Do not modify the oracle.
This is a bounded audit of sampled milestones and net changed paths, not a proof over every intermediate commit or pre-baseline history. No genuine legacy defect was identified. Exact base push runs: zero returned; no dispatch or new Native test.
Prior independent JS model blob f291bb4fe7d4a7567a8d36577bc86907db3f92f6 records 144 pairs, 6624 drops, 72864 steps, 145739 checks, 9 canonical anchors, zero unexpected. It records 6624/6624 first-vs-second-row differences on identical canonical input. Prior model results not re-run or promoted to Native.

## Proposed authorization-dependent experiment
Keep Stage13 source and the historical oracle frozen until authorized. Independently implement a bounded Stage14 visible-grind primitive, with explicit zero-based table rows 0..10 and logical steps r=1..11. Correct selector r-1. Single intentional Stage14-only seeded mutant: for r=1 use index 1 instead of 0; r=2..11 use r-1 unchanged. No out-of-bounds read, no mutation of arithmetic, constants, prior history or SAVE; no copying another language branch implementation or fixtures. Preserve test-only mutant on later correction; never call it historical legacy.
On canonical identical-input isolated step pairs (144 day pairs x 46 drops x 11 steps), predicted 6624 intended RED for r=1 and 66240 MATCH for r=2..11; these are predictions, not native evidence. Use independently generated normative vectors for each step, input, output and range; also verify canonical full chains and anchors separately. Reject r=0 and r=12 before indexing. Require exact source SHA, FPC range checking, bounded runtime/memory, raw logs/exit codes, artifact digest/manifest, independent byte comparison, zero unexpected and all applicable earlier regression gates. No Stage15 until Stage14 acceptance and no main/merge/release.
NEXT: owner authorization of this single intentional fault, or provision of a genuine historical Pascal path. No seeded code implemented; Stage14 NOT_ACCEPTED, Stage15 NOT_STARTED.
