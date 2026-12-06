# Stage56 — lifetime-A 4999/5000 pair adjudication (2026-12-07)

PROJECT_ID: PC-BRANCH-PHP-MALAY. Owner approved exactly two further QA pairs. No 5001 replay or production promotion.

Tested QA HEAD 616c477d2886031efe4201a33cc25afc264babe9; production fcaf1674d2c4125b6794fd37312f68d11aa2a8dd; canonical cc2cf0b422757a5e7c33218ce30cffa8f99c6786. Both live branch heads matched before adjudication. Exact automatic push run 47706066299 completed SUCCESS; jobs 146260782774 (4999) and 146260782857 (5000) SUCCESS, all other listed jobs skipped. Logs read, exact checkout and pinned runner/gate checks observed. Artifact upload digest, API digest, and independently rehashed ZIP bytes agree.

| Year | Artifact | Bytes | SHA256 | Baseline provider s | GMP provider s | Reduction |
|---|---|---|---|---|---|---|
|4999|16011347178|378310|a18f4643932490997d0cbc20560dae028de34eb2363b4db12d3785a825ccab91|42.198059882|7.12141012|83.1238446983%|
|5000|16011287558|391180|c0d424ed6c713affb2b022e3d07ed93058ecc33b85c60488f636f5fb89269ac5|80.330606868|16.231349655|79.7943146606%|

Independent local archive audit: both CRC 58/58, outer manifest 57/57 and exact member coverage; baseline 16/16, GMP 14/14. Nested frozen prior ZIP CRC53/53 and manifests 52/52+15/15+13/13: 4999 SHA256 3390ce71c5915c63a0725a52cdda67f1f7770eaeca7d315a8aa793c2f995ddcc; 5000 f0867747ff6ca1f6c03f019be572fdd19ea71994b2f0224a3b2768f2bad03a50. Both external ZIPs CRC81/81, SHA256 27f6de6de2ff525e32d5d5f7bc55ce41ebeae9d488212f5c07a6a74ee800b500.

For each backend independently parsed seven end-choice events from raw profile JSONL and compared all six fields to fresh gate expected choices and frozen prior paired.json; exact ordered structure objects equal across backends, sorted-key compact JSON digest matches prior and current gate, month lengths and weaving exactly equal reference, stdout raw structure SHA256 verified. Month differential and rank roundtrip PASS. Canonical calculation performed in CI, not reexecuted locally.
- 4999 choices digest b79a816c39be13b364c52adf52a892f543fa44c3f461de0e3bc56ad35a1f66ac; structure 170c05dc4fc7273073b1597d9ce232e3c56e4e679dad7560951e529e6cd05e62.
- 5000 choices digest 9ab79d965cd7c2bbbd1dd3f0b4de394b3f4e12797769b5cc86644e75e1471e5f; structure 4739e7affa94b8c285f766155b6d479f72c028e62b5448fbfc307e0736770956.

Both PHP/runner exits 0, empty stderr and gate exit 0, original 536870912 byte AS/PHP512M, 900s CPU/wall verified in resource commands and receipts. Allocation syscall scans independently found zero ENOMEM and zero '= -1' failures (4999 baseline/GMP 1676/1453 lines; 5000 1951/1672). Both use candidate BigInt 049bdf73242b24a51357da1ab832df6c92c69d83 and lifetime overlay a522a7b18a48a711da4b1803aa75da86802255c0 SHA256 9954116963b1b0470b3eb38f1f8b9c4a25a942d2fa020da00cb377a73ecf84c9; reverse_diff_exact and worktree_removed_and_sources_clean true in each receipt.

4999 total seconds 110.945777264/10.263174069, PHP peak bytes 178257920/16777216, max RSS KiB 212276/91332. 5000 total seconds 204.583024258/22.738064924, PHP peak bytes 231735296/40894464, max RSS KiB 258172/115736. Traced measurements, not clean uninstrumented production benchmark.

Decision: both PAIRED_YEAR_PASS, QA-only. Together with previously adjudicated 5001 (run 47621519642), same-candidate three-real-year pair evidence is present. Stage56 remains NOT_ACCEPTED; raw_parity=false; provider not accepted. No production edits, main, merge, release, duplicate dispatch, or replay. Remaining full acceptance requires original nine five-field targets, boundary/failure gates and exact full Native workflow on qualified candidate. Next: reconcile original full acceptance contract with QA overlays, prepare bounded QA-only qualification plan and identify any genuine scope decision before additional execution/promotion. Do not treat pair evidence as full parity.

Evidence: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47706066299
