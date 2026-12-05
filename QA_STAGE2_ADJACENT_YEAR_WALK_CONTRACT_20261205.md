# Stage2 QA contract — actual adjacent-year walk

Project: PC-BRANCH-LOGO-IDO
Branch: qa/logo-ido-stage2-final-date-audit-20261205
Runner: job adjacent-year-walk in .github/workflows/logo-stage02-final-date-names-qa.yml (existing branch-triggered workflow).

The net QA-only file delta from base c786b65 is exactly seven paths: the existing names workflow, the two contracts, and the four names/adjacent-year candidate and driver files. No production source or normative-reference file is changed.
Base: c786b65da541c4ebf4e103d3d2fc6a119ede3a85
Scope: isolated QA only; no production changes, protected-branch changes, merge, release, or Stage2 acceptance.

Execution dependency: the workflow job adjacent-year-walk has an explicit dependency on names-native and runs only if all three names Native shards pass on the same push SHA. If the names subgate fails or times out, adjacent-year Native work is skipped. This is sequencing only; it does not replay or alter the already accepted year-anchor and signed-extension evidence.

## Frozen input evidence

The walk imports, without replaying signed-gap Native tests:

- Year-5000 anchor artifact 15539081132, outer SHA256 0b6fb8a34fecc63e9035d2982211dee1664c793958c22cc2a381ca16361b030d; inner anchor archive SHA256 db3f58cca2ee88b272147ec6778b3ca7b48cefde94811e1d0439930e2d64bc3c.
- Negative extension artifact 15541791325, SHA256 28b90a6eee92a53bb14ecd9cfe03f80fb3afeccccd092a698df2dede0b95afac.
- Positive extension artifact 15543243791, SHA256 7c37b992797acfeb4b8d877baf60b2ad1ca4426b6015037bdeb7971b7b1c19bf.

The negative and positive Native artifacts must independently show exit 0, Y_NATIVE_CHECKS 10 and Y_NATIVE_PASIS. The older combined review artifact is not imported because its generated extended_gates.logo was malformed. The new import reconstructs one outer Logo list around each row sequence and verifies exact generated SHA256: anchor_record.logo 8d78e8e88a8da95a783ca6e1b4845fae713fa7333af605e6751472d72a9dfa1b; extended_gates.logo b58fd534f4f8ef0c6c9f4fbdb78f4559441fde32abeccefd53f3e7e0a11a700b.

The imported anchor record is also recomputed against the current frozen normative reference after seeding the same accepted gate rows. This checks compatibility with the current oracle rather than trusting the older anchor artifact's oracle version.

## Mathematical contract

A year record is [yearNumber, openIndex, closeIndex, openDayBI, closeDayBI]. It is valid when:

- closeIndex - openIndex >= 6;
- 252 <= closeDayBI - openDayBI <= 5778;
- the open and close gate indices resolve to the exact imported BI days.

The next year uses the known year's closeIndex/closeDay as its open boundary. Its candidate close indices are searched in ascending order until the day span exceeds 5778, retaining pairs that satisfy the year constraints. It uses ASK(ctx,1,11), with ctx = sauce(calculationDay, openDay), to select a one-based candidate rank.

The previous year uses the known year's openIndex/openDay as its close boundary. Candidate open indices are searched in descending order, with the same constraints. It uses ASK(ctx,1,12), with ctx = sauce(calculationDay, closeDay).

The candidate must use the real production sauce/ASK/choose.short path. It must not call nr.*. The Native driver independently reconstructs the same details using frozen normative nr.next.candidates/nr.previous.candidates, nr.sauce, nr.ask, nr.choose.rank and nr.year.make.

## Acceptance

- Re-import exact accepted artifacts; no signed-gap recomputation or replay.
- Review imported coverage with the existing 23-check adjudication driver after correcting the list wrapper.
- Recompute the year-5000 record against the current frozen oracle.
- Compare candidate and normative next/previous candidate lists, ASK streams, ranks and full five-field year records.
- Verify boundary continuity, year number +/-1, and find-year routing at openDay, openDay+1, closeDay and closeDay+1.
- Verify actual find-year walk in both directions.
- Pinned UCBLogo 6.2.5 commit a0215433f07384e4c42fe247525867f11e6f32f7; 2 GiB virtual-address cap; 2 build jobs; Native timeout 2,400 seconds.

Expected markers: Y_NATIVE_CHECKS 23; Y_NATIVE_PASIS; YW_NATIVE_CHECKS 33; YW_NATIVE_PASIS.

A PASS accepts only this adjacent-year QA subgate. It does not accept month counts/lengths, weaving, cutlet materialization, the final five-field date, or Stage2.

## Verified names-rank/unrank prerequisite evidence — 2026-12-05

The names-rank/unrank Native subgate completed successfully before this adjacent-year run was enabled:

- Exact QA commit: `580e94a0c1a3fbe1aa172fb06fbb21fe46b2ef60`
- Branch: `qa/logo-ido-stage2-final-date-audit-20261205`
- Push workflow run: `47523422011`; Native job: `145684540644`; both completed/success.
- Host fixture: exhaustive 16,064 permutations, 256 real-catalog boundary checks, and 132 invalid-input checks.
- Native phases: exhaustive 2,365 cases / 4,751 checks; boundary 256 cases + 132 invalid + 6 guards + 3 catalog checks (909 checks); integration 2 ASK cases / 19 checks. All three phase exit codes were 0. Aggregate markers: `ND_NATIVE_CHECKS 5679` and `ND_NATIVE_PASIS`.
- Runtime: pinned UCBLogo commit `a0215433f07384e4c42fe247525867f11e6f32f7`; 1,200-second timeout per phase; 2 GiB virtual-address cap; build parallelism 2. Resource records: exhaustive 26.24 s / 11,888 KiB RSS; boundary 11:49.63 / 23,532 KiB RSS; integration 14:14.19 / 21,904 KiB RSS.
- Evidence artifact `15934724935`, GitHub SHA-256 `a9376161e090e13bac8363c8415904d86e63c544ad580de39ce7294c44053597`; ZIP CRC passed and all 17/17 manifest entries matched. Its `source-sha.txt` equals the exact QA commit above.

In that run, the `adjacent-year-walk` job was skipped because the push did not change one of its watched adjacent-year candidate/driver/contract paths. This was a path-filter skip, not a failed test and not an adjacent-year acceptance.

This contract update deliberately changes a watched path. The next push must first pass `names-native` on its own exact new SHA; only then may `adjacent-year-walk` execute on that same SHA. The names Native result above is recorded as predecessor evidence, not substituted for the new exact-SHA run. This update changes no candidate, driver, production source, or normative-reference file.
