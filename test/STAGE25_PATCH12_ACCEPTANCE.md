# Stage25 Patch12 bounded Native acceptance

Date: 2026-12-11
Status: ACCEPTED_NATIVE_PATCH (bounded circular DROP_46 successor only)
Tested commit: 81b4291e8f9a7bf8f4c0484cc76152b28320e037
Tested tree: 6e4e395dfc5fa3dae19baa7970d01281941a99ba
Tested parent: 64e502cfe501caaf1de36539d25737b565be80d4
Ref: refs/heads/Fortran+English

## Evidence and gates

Automatic push run 48824046643 completed SUCCESS: 26 jobs succeeded and Stage13 was intentionally skipped. Canonical Names Lock run 48824046397 completed SUCCESS: 8/8 required jobs succeeded, with 8 failed, 2 successful and 1 skipped non-gating legacy diagnostics. No manual dispatch was made.

Stage25 job 150143614671 succeeded. Its 24672-byte ZIP has SHA256 17d1e130a0a14ebcea2c924b7b34ea16a15a987456096e02aaf7dac61082dc26, matching the upload log and API metadata. Independent archive CRC verification passed 27/27; SHA256 manifest verification passed 26/26. Commit, tree, parent, ref and the 13 expected changed paths match. Preflight checked eight source/acceptance pins and git diff --check. GNU Fortran 13.3.0 checked compile, Native, Python 3.12.3 oracle self-test and comparison all exited 0 with empty stderr. Native elapsed 0.04 s, maximum RSS 2376 KiB, under the 60 s / 512 MiB virtual-memory caps.

The independent oracle self-test passed 5/5. All 5042 output lines matched in a separate replay from lexicographic permutations and circular-successor arithmetic: 720 permutations, 4320 exact queries, 3456 corrected and 864 preserved; Native reported 1440 pre-latch and 1440 invalid-ID rejections, 4320 pre/post-stir comparisons and 13680 state checks. The first independent replay initially misread the output field order and status field; the corrected replay uses corrected successor, fixed legacy successor, and status 0, and matches every line.

The following 14 downloaded archives independently matched API and job-upload SHA256 digests and ZIP CRC. Where a SHA256 manifest was supplied by the stage workflow, all its entries were checked.

| Gate | Job | Artifact | ZIP SHA256 | Manifest |
|---|---:|---:|---|---|
| Stage16 | 150124521254 | 16543564356 | 668282aea8d4064d9d38185d97c7c7bb9736e5999d37b2abc69de9213ff59e19 | 20/20 |
| Stage17 | 150124798241 | 16543069393 | 7106adc5aa5f16964a584ad14e4d9bbddc085603c92a4c12436b1ed7b01aa2e7 | 22/22 |
| Stage21 | 150126130708 | 16543954980 | 91f9b065b297ab9bbe02066f3d91f01c085aa9d0dbdd7b812ef7f67523f8aed3 | 22/22 |
| Stage22 accepted-source skip | 150143159667 | 16546163975 | 712f8e679f6820cc518ab57e755a4a65a78277c3f6f78f4e5f0b8f272d0c192b | 6/6 |
| Stage23 accepted-source skip | 150143286906 | 16545264865 | 92764e2518f7f1727d6f4e650d4eb8bdd59af06e29442e9fede6b14f9222b664 | 4/4 |
| Stage24 accepted-source skip | 150143429896 | 16547093430 | 020a5b142b81598611351de2f82dbd5078d850dd5d87b3bc28d570e8e3647944 | 8/8 |
| Stage25 | 150143614671 | 16546623222 | 17d1e130a0a14ebcea2c924b7b34ea16a15a987456096e02aaf7dac61082dc26 | 26/26 |
| Full-date | 150121042573 | 16544899954 | fab4b6a4453e127adf6167cc1b1334ef181a57691a0e840a29850b660de57b9c | not supplied |
| Cache sequence | 150134595147 | 16546873674 | 3463ed2bbe5b96546b1aab398d2390b9cfd54b196e12a5e09dfada8460c690b7 | not supplied |
| Seal32 | 150120322287 | 16544590334 | f7f4e640968972ca61dd37ab7389257664caf384f2920eb79e517fc617cafa38 | self-reference caveat |
| Canonical full year | 150120322017 | 16544293287 | 3ee0e9d48a64f0d5c38fddcb91476758b9b73c05f05f779841adf224d2cbde03 | not supplied |
| Patch01 | 150120321483 | 16543953514 | b18af16a1c8578b91148aef02388eb91db3fc32201076e2155e63410b88c0593 | not supplied |
| Gate cache | 150120321877 | 16543278345 | 4427048445533bc1bf0a9fb6ca92cd8d2e9f3a82a267a9cd4cfdb2e1f47d48d8 | not supplied |
| Ordinal correction | 150120322231 | 16542868679 | 592e7ec76e8503fa7109ce824f237a98d440330872a6343abe7d8e5cda72dd7b | not supplied |

The full-date JSON fields match 36/36 cases and 180/180 fields; source_bytes_verified=false. Cache sequence reports 2/2 modes, 48/48 calls and 240/240 fields on the exact tested commit. Stage22/23/24 verified accepted-source skip markers, not fresh Native runs. The Seal32 inventory includes a self-reference mismatch; outer ZIP digest and CRC pass. The original Patch12 source was recovered as parsed text, not raw bytes. These limitations do not imply full Stage01 acceptance.

## Scope and next action

Only the separate read-only Patch12 query on the immutable DROP_46 latch is accepted. The legacy fixed-ID path and predecessor source/test/oracle/contract blobs remain unchanged. No full recurrence, Stage26, release, merge, main update or full Stage01 acceptance is authorized or claimed. Adjudicate automatic CI on the documentation/workflow-only acceptance successor; its Stage25 accepted-source gate must prove exact parent, paths and unchanged source before skipping duplicate Native execution. Recover Stage26 specification only after that regression is verified.
