# Stage56 — 5001 lifetime-A pair adjudication (2026-12-06)

Scope: owner-approved single 5001 pair only, QA branch; no production promotion, no rerun, no Stage56 acceptance.

- QA tested HEAD: 06ac00ef23ff9969c4655d056b3831c5f3cf2d5f. Production HEAD: fcaf1674d2c4125b6794fd37312f68d11aa2a8dd. Canonical: cc2cf0b422757a5e7c33218ce30cffa8f99c6786.
- Automatic push run 47621519642, attempt 1, completed success; job 145993449217 success. Other listed jobs skipped.
- Artifact 15975622737, 228787 bytes; independently downloaded SHA256 5501f94ac0d5c08bd4cf9db8514e9f839556b5f0a612f2d72456e9be90ebee2f; CRC 57/57; PAIR-SHA256SUMS 56/56, baseline 16/16, GMP 14/14, external ZIP SHA256 27f6de6de2ff525e32d5d5f7bc55ce41ebeae9d488212f5c07a6a74ee800b500 CRC PASS.
- Live tested-tree runner/gate blobs e18635a5664d90381ea03f412a4ab84de098630e / ea2684d925d488d3701bb7c0d06f83ee5776644a; adapter df4df92059bb448067d85fea2d620e3ae037330b, worker 09fbb522f1d1c7c0333e1484d26090380ee1d8c1.
- Same patched BigInt 049bdf73242b24a51357da1ab832df6c92c69d83 and lifetime overlay 05a348188f1752c8f10699ea7b76ecd24ad44238 -> a522a7b18a48a711da4b1803aa75da86802255c0 (SHA256 9954116963b1b0470b3eb38f1f8b9c4a25a942d2fa020da00cb377a73ecf84c9); both reverse-diff and worktree_removed_and_sources_clean receipts true. GMP-only extra overlay provider/harness.
- Limits: 536870912 bytes AS, PHP 512M, 900s CPU/wall per backend. Both PHP and runner exits 0, stderr empty; allocation traces independently scanned: baseline 2314 lines, GMP 2251, zero ENOMEM and zero '= -1' failures. Gate exit 0, stderr empty.
- Recomputed from both raw profile JSONL files: seven unique successful choices equal independent frozen gate output and SHA256 a693fd0687a995f8ca157267502de4813a8a934b7283805f45ec587143e73930. Independently hashed ordered structures 7eec10f59d0e9cfd9e432f9da6710b6dc5c8fcc28986d15f827e695fc4a3e0a9, exactly equal; month lengths and weaving match frozen reference year 5001; stdout raw structure hashes verified. Month differential and rank roundtrip both PASS. Independent canonical computation executed in CI, not rerun locally.
- Provider times 153.356509763 / 18.938542615 seconds (baseline/GMP), speedup fraction 0.8765064316847848, original >=20% gate PASS. Total 418.483280702 / 28.591891376 s; wall 419.08 / 29.18 s; peak PHP 321388544 / 38273024 bytes, max RSS 334288 / 129392 KiB. Traced measurements, not clean production speed benchmark.
- Decision: PAIRED_YEAR_PASS for 5001 lifetime-A QA candidate only. raw_parity=false; stage56_accepted=false. Earlier 4999/5000 passes were on pre-lifetime overlay, not evidence of same candidate across all three years.
- NEXT: review Stage56 original acceptance contract and exact source/overlay scope, prepare a bounded cross-year qualification plan for the identical candidate without dispatch or production edits until scope is established; preserve historical evidence and do not rerun 5001 absent new justification. Do not claim full acceptance or promote from this pair.

Evidence: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47621519642/job/145993449217
Artifact: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47621519642/artifacts/15975622737
