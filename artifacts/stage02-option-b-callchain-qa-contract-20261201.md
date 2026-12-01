# Option B call-chain QA adapter (2026-12-01)

Baseline: 8a16bf30dde9c2d5da48d95c77c6be019ab55dcc, run 46531749537, artifact 15433370579 (verified ZIP SHA256 794dd4ce8a64a6413903809f97d80727e67130d5f4b114703b7cc9d94c4f76a8, all 49,016 events rechecked locally). Baseline is a temporary TMP8 fix, not Option B.

New QA preparation derives the primitive from candidate blob acbbd15e24c2f7eec8f8cabe49df10292f9a880e. Only generated WAT is adapted: legacy ABI uses 64-byte aligned cells within 64 MiB; inactive limbs may be stale and are interpreted as zero in locals. Candidate arithmetic and status checks remain intact. Adapter traps on nonzero status; no global scratch or TMP8. All 16 callsites retain instrumentation. BigInt event oracle, five year fields, directional seals, source byte immutability, and destination tail and inactive-limb checks are required. Baseline and candidate generated WAT hashes are preserved separately. Watchdog 300s, sampled RSS 1 GiB, heap 256 MiB retained.

QA-only, not production integration, WasmKit Native, or Stage02 acceptance. No inverse selector requirement. Exact-SHA completed CI with logs and artifact required.
