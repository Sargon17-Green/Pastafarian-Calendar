# Stage27 Patch13 bounded Native acceptance

Accepted on 2026-12-12 for the short directional selector in Fortran+English. The historical selector remains unchanged and is called once on the first covered answer. The patch skips the rejected suffix exactly in either direction. The original 5840 vectors produced 762 corrected and 5078 preserved selections. This result covers selection on a supplied ring. No statistical uniformity, full recurrence, wide selection or full Stage01 acceptance is claimed.

| Identity | Value |
|---|---|
| Tested SHA | b40e089909fd5c43997eac4a9c2d255cab517bed |
| Tested tree | f00121323b75526e3e15eee73c9713a34ab4a86d |
| Parent | 9713125b040a0e99cd5d645b3130eb06a5d18001 |
| Ref | refs/heads/Fortran+English |
| Automatic main run | 48994405642 |
| Canonical Names Lock | 48994405581 |
| Native job | 150708625738 |
| ZIP artifact | 16626622337 |

## Required evidence

Stage26 acceptance successor runs 48991233042 and 48991233014 passed before integration. Its Stage26 job 150695680438 checked the accepted-source skip. ZIP 16625630884 verified 14 CRC entries and 13 manifest hashes including the two repair paths, 14 integration paths and 11 acceptance paths. The 32 regression ZIPs passed 520 CRC checks and 420 manifest checks. The automatic Seal32 evidence manifest now validates all nine payloads and excludes its own output.

The Stage27 push changed exactly 16 paths. The workflow preflight checked 12 Git blobs, ancestry, the preserved Stage26 record, the exact path set and whitespace. All 22 source SHA256 entries matched the independently assembled inventory. The Fortran source has one legacy call after validation and rejection. Every small ring from 1 through 20 was also walked literally in Fortran. The Python oracle used an independent first-hit search, checked the preceding ring element and rejected 22 corrupted streams.

| Inputs | Rows | Corrected | Preserved | Rejected starts |
|---|---:|---:|---:|---:|
| Small rings | 5740 | 742 | 4998 | 886 |
| Original full-width cases | 100 | 20 | 80 | 28 |
| Other boundaries | 1244 | 327 | 917 | 404 |

All 40 invalid input controls returned status 1 and four zero fields. Both directions reached a maximum tested offset of 2^126 − 1. All 7124 rows and the final marker matched byte for byte. A separate replay against the Stage26 Native archive confirmed each prior raw selection, each corrected selection, the offset and the accepted coordinate. The other boundaries and all invalid controls also matched.

GNU Fortran 13.3.0 used F2008, warnings as errors and runtime checks. Python 3.12.3 supplied fixtures and audited the stream. Each command exited zero with empty stderr under the 60-second and 512 MiB virtual-memory limits.

| Command | Seconds | Peak RSS in KiB |
|---|---:|---:|
| Fixtures | 0.04 | 19576 |
| Compile | 1.60 | 26100 |
| Native | 0.04 | 2572 |
| Oracle | 0.13 | 20468 |

| Output | SHA256 |
|---|---|
| Fixtures | b1f1becc3c8d3fd86b6ddf6fda0c83a5edccf2c8d94e7ee7587514781d68cd52 |
| Native | 4f4e393d8fb9d1527a55c0b5902d9e408ed2dc61c3f479de9afa2557ae67d6b7 |
| Oracle | d5fcabae9a68c459b8d7033a78bd046dcecc7e02f9023088faa13330f06b0b1f |

The job log reported STAGE27_NATIVE_PATCH_GATE_PASS. The 52684-byte ZIP passed CRC 29/29 and manifest 28/28.

## Regression evidence

Main completed with 28 successes and one intentional Stage13 skip. Stages 16–21 passed Native and oracle checks. Stages 18–21 retained compiler warnings in their own evidence. Stages 22–26 verified accepted sources and skipped duplicate Native execution. The date differential matched 36 cases and 180 fields. The cache differential matched 48 calls and 240 fields. Source byte verification remains false for the full-date comparison.

All eight required canonical jobs passed. The remaining non-gating diagnostics recorded eight failures, two successes and one skip. The canonical year matched 4399 month IDs, 21995 fields and 17596 rank results. Seal32 matched 4399 IDs and five fields. Cache structure passed 215 assertions. The entrypoint passed 58 assertions in its limited scope. Full Stage01 remains NOT_ACCEPTED.

All 33 downloaded regression archives matched API sizes and SHA256 digests and the corresponding upload logs. All 549 ZIP members passed CRC and all 448 checked manifest entries matched.

| Check | Job | Artifact | Bytes | Members | ZIP SHA256 |
|---|---:|---:|---:|---:|---|
| Month endpoints | 150696099679 | 16625411771 | 5289 | 22 | beb13ba48b520e456f665315f700fd0f518ead864f58b00d06af7a31d54fbc7f |
| Year neighbors | 150696099862 | 16624947504 | 3309 | 10 | 1fa959277917f43dcd175309334e81acd02d0bc29dfbb20f055534b408fbcf45 |
| canonical-scroll-stir | 150696099916 | 16625705572 | 28745 | 19 | dbe37d9cad3f0783abb4183d28b3a1b3f8cc45cc6e12731066c4bbd8e4c4c381 |
| stage05-patch02 | 150696100045 | 16625208059 | 2815 | 10 | 1d0195dd941f2e98d7db0d500cf699fb31f2d2abe214f2c9ae0388bc33aa55fe |
| stage06-discovery03 | 150696100046 | 16624753452 | 3134 | 11 | 8e3fb80c150981af460d8b32e6cc1a76b6c0295877cb8dbec2d2e367820ff1de |
| stage04-discovery02 | 150696100114 | 16625307363 | 2805 | 10 | 7dd495f518a9fdb2932dbe4202781b3da5a5928f95b9fe2d338509e32a0a6717 |
| stage07-patch03 | 150696292272 | 16624533605 | 4367 | 15 | 7ebab8f4ceabaf7d9d8e4b815f3afbd46783a13ee9ebfaa256b93e5c693838f8 |
| stage08-discovery04 | 150696489684 | 16625521256 | 14940 | 13 | d80ed620b99ec61adc40e6a0b14e445bac2c0d20f4c0d044442e2183932c5e6a |
| stage09-patch04 | 150696570827 | 16625476580 | 24931 | 21 | 325f99011ee032c965722c5785f455e23540fcecd51788503e2a9602510737ac |
| Full date | 150696604458 | 16625886451 | 9381 | 10 | a8eadf15bf2d935a3f9886a338a4d28f6c36714278cb3342d91bde6ad52c119f |
| stage10-discovery05 | 150696717624 | 16624967261 | 6201 | 16 | 9f7cfc865b0fe4d22030b1dad36eedf4691d2c80ef4c2327dc1a9d3f89ec809b |
| stage11-patch05 | 150696904824 | 16625705827 | 6454 | 16 | 605592162b0c59d31ab14ac410e2e453472122042b92892280b572ba0ad50668 |
| stage12-discovery06 | 150697020417 | 16625411905 | 23243 | 87 | 0ed3266d280ab4a3421e51496c5088f82210e477b69992d5de14d4cbf484a68c |
| stage14-discovery07 | 150697189561 | 16624434004 | 4710 | 16 | 41f02b5709baf913e1df10bc0f000da0ebe0198bba6a272757c2597ed23a035d |
| stage15-patch07 | 150697379681 | 16625248152 | 3953 | 16 | 6c211ddb07194ffa766ad0349335dab363d03a0800a756246be33a99d8686549 |
| stage16-discovery08 | 150697510798 | 16625676688 | 9905 | 21 | 51f1447e67ca289c7624398b52e34a667f7dd566bb9ed8e0512453e9e900117e |
| stage17-patch08 | 150697748440 | 16625208955 | 10324 | 23 | 9f6a508bc209573e3c6020d2ef06f73103fd9d7d7138c58400431bb16f50294c |
| stage18-discovery09 | 150697855267 | 16624534258 | 12374 | 23 | ed49dfde8e0e78a76110866208d2dc0c62488d2ca36088fcbcbe719524c84378 |
| stage19-patch09 | 150697972397 | 16625322722 | 14006 | 23 | 8571db396c93eba05fa5e80ada790d6bd90ad2f3e8278fe8865bd11e7291f761 |
| stage20-discovery10 | 150698081756 | 16624723563 | 122584 | 23 | b911d018cd2855f21239d131f2b4953f599b813978475daeb775f63c15477900 |
| stage21-patch10 | 150698219740 | 16624877994 | 32558 | 23 | bd3a941a5d5612377a625947a15f43ce0898033487fdd20b380955ba8e4bfb78 |
| Cache sequence | 150701889588 | 16626962756 | 3314 | 6 | 873418423fd5c251dbbb10c5f4166e7e5d5a448d874dc523be1c7d2f237b2b63 |
| stage22-discovery11 | 150708248421 | 16626882968 | 2229 | 7 | abdf6c8767b371d4cf62c5a78d48fcc0785e423f0a02586af10f962a419d7279 |
| stage23-patch11 | 150708300531 | 16626608624 | 1367 | 5 | 43bcb5070487dfa0e3d575e7e4b8e2f9a396ecd3cb4855133644dcdb2c896515 |
| stage24-discovery12 | 150708372265 | 16626976444 | 2450 | 9 | c87ce3acb17468607e635510f6ed58c5f434cdf4bb440232df8f456427d0103b |
| stage25-patch12 | 150708485024 | 16626208959 | 3002 | 11 | 645eecc16118188c6f2b7c95809e0c159d0cbdd376a2819f0ca11f222bfc2ba8 |
| stage26-discovery13 | 150708549551 | 16627121680 | 4851 | 14 | a4a7d5aaedd9091a1718a5f019c200a4802f2f52ba60deb1374d70bda820beb3 |
| stage27-patch13 | 150708625738 | 16626622337 | 52684 | 29 | d45cc085cb704bced7bbeb4f09f593515c17fe99bea70871dbf700f98e7e789c |
| canonical-ordinal-correction | 150696099211 | 16625216660 | 3512 | 14 | d36b67d6c754b5868c090a13d05da5285673d68eb237feb3371dc8cc2d64f5a7 |
| patch01-native | 150696099252 | 16625506140 | 1956 | 7 | cad4b41292075d6b9a15219cac7c502d82045a1088f53af26c3b759c286ee408 |
| stage01-gate-cache-structure | 150696099270 | 16625466375 | 1255 | 1 | 4da17fd267ac6214f8cc3e64db6f4bd7acb8ae8880bc1bd48d8995406222cdc6 |
| stage01-canonical-full-year | 150696099274 | 16624423930 | 161667 | 8 | 0e75a6b70eab677711fdf0f27811edf958f76519d1c727bc7c5ac971ded88a98 |
| independent-seal32-full-unrank | 150696099363 | 16625106791 | 22949 | 10 | ce4a0f13ab6d8c7ac21c942c0c0b873f980083ab478673b117bce9312f9d186a |

Verify the acceptance successor against the pinned tested source and exact documentation and workflow paths. Skip duplicate Stage27 execution only after the accepted-source gate. Continue with Stage28 Discovery14 in canonical order.
