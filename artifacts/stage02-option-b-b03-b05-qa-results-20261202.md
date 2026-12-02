# Stage02 Option B — B03 Host and B05 Native QA results

- Project: PC-BRANCH-WAT-SPANISH
- Branch: WAT+Español
- Report date: 2026-12-02
- B05 execution SHA: 0ff2ee9490168c020b9782baa50ac13ffe938b08
- B03 Host execution SHA: 7001146aee0fc6c25cfeeda23e47d201ee7696a5
- Locked normative WAT blob: 70267bb5730678f81d6138a2224d6b8d9a193eb8
- Option B candidate blob: acbbd15e24c2f7eec8f8cabe49df10292f9a880e
- Production source modified: false
- Stage02 accepted: false

## B03 Host isolation — PASS

- Workflow run: 46932041957; job: 143643085175; attempt: 1.
- Artifact: 15634458848; archive SHA-256: 34b7fb6b3709f444dd6700b11fd765d63347657795395cbc3e9cffab5accd530.
- Native runtime: Node.js WebAssembly host adapter QA; exit code 0; elapsed 42.075558 s.
- Watchdog: 300 s; Node heap cap: 256 MiB; sampled RSS ceiling: 1 GiB; peak sampled RSS: 307335168 bytes; no timeout or RSS breach.
- A/B/A results: A1 and A2 are byte/value-identical:
  - A: year 5000, cutlet Escorpión, day-in-cutlet 949, month Codo, day-in-month 54.
  - B: year 5000, cutlet Palgurash, day-in-cutlet 1, month Babilonia, day-in-month 64.
- Foreign opaque handle rejection: PASS.
- Signed-wide and UTF-8 codec: PASS.
- Invalid/resource atomicity: PASS.
- The host contract scope is isolated host ownership and result copying; this run does not claim a full negative/zero-year calendar execution.

## B05 Native anchor and directional year boundaries — PASS

- Workflow run: 46932609030; job: 143645359032; attempt: 1.
- Execution SHA: 0ff2ee9490168c020b9782baa50ac13ffe938b08.
- Artifact: 15634985188; archive SHA-256: 37f2eeb2fa0b82c2aac29b511e42de142f4d07a776d2d15bfaa7f1a31a496a5d.
- Native runtime: Node.js WebAssembly + WABT-compiled temporary Option B QA module; exit code 0; elapsed 8.578645 s.
- Watchdog: 300 s; Node heap cap: 256 MiB; sampled RSS ceiling: 1 GiB; peak sampled RSS: 237285376 bytes; no timeout or RSS breach.
- Candidate WAT SHA-256: 4f608dbf985d4d4cf210bf9ce70f638e35991a4d2eab2a287a75b7ee62f3d6b7; candidate WASM SHA-256: 09df98e5da566bd1b9b42c73a9b11c425c681ec02f4d44f996d7abccc4b84be5.
- Independent oracle: arbitrary-precision Python, based on the pinned Scroll tables; no WAT import or copied Native fixture.
- Native year-5000 anchor export wide_year5000 matched all five fields:
  - year 5000; open index -4; close index 4; open day -15057703; close day -15053459; length 4244.
- Previous direction, seal 12:
  - source year 1 -> year 0; candidate count 6; rank 5.
  - source year 0 -> year -1; candidate count 7; rank 3.
- Forward direction, seal 11:
  - source year 1 -> year 2; candidate count 9; rank 1.
  - source year 0 -> year 1; candidate count 7; rank 1.
  - source year -1 -> year 0; candidate count 6; rank 6.
- Each directional transition matched all five year-record fields and the shared open/close index and day boundary.
- Seven boundary witness sets (anchor, year-1 seed, two backward outputs, three forward outputs), six witnesses each: open-1/open/open+1/close-1/close/close+1 produced false/false/true/true/true/false in every set.
- Forward and backward same-target-year overlaps were reported separately. Observed non-equality is diagnostic only; no inverse requirement was imposed.
- Call-site instrumentation covered all 16 sites with 64146 events; no source-byte immutability violation was recorded.
- Event log SHA-256: b3b478eae02b311d8c029e946fc77f3560a805b23758e092216f20610ebff25b.
- Expected/oracle SHA-256: bd11b9997c7a922912c35fa83afb6e0d8b1cbcb673b0f09f8b904649ac0ea222.

## Adjudication boundary

B03 Host and B05 focused QA gates are PASS. These results do not accept Stage02 as a whole. B06 (exhaustive small family/weave plus independent five-public-field Native differential), B07, B08, B09, and B10 remain open. No production integration, Stage03, main, merge, or release was performed.
