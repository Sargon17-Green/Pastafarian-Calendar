# Stage28 Discovery14 bounded Native acceptance

Accepted on 2026-12-13 for Fortran+English. The short selector covers exactly
floor(M/N) complete blocks. For N greater than M that interval is empty.
The probe observed the missing wide selection on every such valid request.
It returned status 2 without entering an unbounded search. This establishes
the gap on the tested inputs. Patch14 and full Stage01 remain separate.

| Identity | Value |
|---|---|
| Tested SHA | 7747677c1e174b63673bf2557dc1cb9e5e50a6d7 |
| Tested tree | c15b9dfd2b0566e5c4a4f369f49d210da11290c6 |
| Sole parent and Stage27 acceptance | 8b03d6e7350af9590878c524dbb1280730fd5c59 |
| Ref | refs/heads/Fortran+English |
| Main push run | 49097572524 |
| Canonical Names Lock | 49097572462 |
| Native job | 151039973447 |
| Artifact | 16671445137 |
| ZIP SHA256 | 92e2d3d1f25a80243c7d81cdf9d9b65bee39839c4d205aaf9549663d4bd7bee1 |

## Observation and independent checks

The Stage27 acceptance successor passed runs 48998607095 and 48998606963
before integration. Stage28 changed the expected 17 paths. The preflight
checked ancestry, the Stage27 record, 14 pinned blobs and whitespace.
All 25 source SHA256 entries match the tested Git files. The 28840-byte
archive passed 29 CRC checks and 28 manifest checks. The job emitted
STAGE28_NATIVE_EXPECTED_RED_GATE_PASS and the oracle rejected 29 corruptions.

| Domain | Rows | Short success | Unsupported wide | Invalid |
|---|---:|---:|---:|---:|
| Small rings | 2660 | 406 | 2254 | 0 |
| Actual width | 508 | 148 | 360 | 0 |
| Invalid controls | 44 | 0 | 0 | 44 |
| Total | 3212 | 554 | 2614 | 44 |

Independent replay reconstructed the weighted digit sum directly, walked
small rings literally and bisected the rejected suffix for actual-width
cases. All 165241 Native bytes including the final marker matched.
The independent reconstruction also matched the entire wide reference
digest. Of 2614 wide choices, 1793 exceeded M. Rejection advanced the
assembled coordinate for 245 forward and 244 backward cases.
These wide choices are test references only.

GNU Fortran 13.3.0 ran with F2008, warnings as errors and runtime checks.
Python 3.12.3 supplied the independent oracle. All four commands exited zero
with empty stderr under 60 seconds and 512 MiB of virtual memory each.

| Command | Seconds | Peak RSS in KiB |
|---|---:|---:|
| Fixtures | 0.03 | 17960 |
| Compile | 1.99 | 31464 |
| Native | 0.05 | 2568 |
| Oracle | 0.18 | 19064 |

| Stream | SHA256 |
|---|---|
| Fixtures | a45307b3ef16ac8c8dd54ce172d937b61f8196a410ef5db5e130c159be114e6d |
| Native | 8c482d68f6884458995e7db3338a631639de1982050ff7fe2b0aea9716c9684d |
| Oracle | 9558a53b10f60fb1be5b7b48e509f28c8ac250ad07d72a7899f8022643a5583b |
| Wide reference | 43b1b5344382d7738014d5637b88f756bcd3c4f7b05f19a8b1d383f09bd0ed38 |

## Regression evidence

Main passed 29 jobs. Stage13 was skipped by its exact-SHA condition.
Stages 22 through 27 verified accepted sources before skipping duplicate
execution. All eight required canonical jobs passed. The separate legacy
diagnostics had eight failures, two successes and one skip. Both runs
completed successfully. All 47 executed jobs had logs for the tested SHA.

The full-date differential matched 36 cases and 180 fields. Its
source_bytes_verified flag remains false. The cache comparison matched
48 calls and 240 fields. Canonical year checks matched 4399 month IDs,
21995 fields and 17596 ranks. Seal32 matched 4399 IDs and five fields.
Cache structure passed 215 assertions. The entrypoint gate passed 58 of
58 assertions within its limited scope. Full Stage01 remains NOT_ACCEPTED.

All 43 downloads matched API sizes, upload IDs and SHA256 digests and passed
CRC checks. The 34 gating archives below covered 560 ZIP members and 438
manifest entries, including nine Seal32 payloads. Source lists resolved to
160 distinct paths with matching SHA256 digests at the tested SHA.
The nine additional diagnostic archives had 23 members.

| Check | Job | Artifact | Bytes | Members | Manifest entries | ZIP SHA256 |
|---|---:|---:|---:|---:|---:|---|
| stage01-gate-cache-structure | 151028013476 | 16669412049 | 1255 | 1 | 0 | 2cb1796b1a622d9abef25b2e027106e9181bf15d5df991ab9a2d4382d361ae98 |
| independent-seal32-full-unrank | 151028013532 | 16668514181 | 22946 | 10 | 9 | ecd0b9ef44d5ac15f8d1e89e17f0776dc0666cbd9393ce01b45bd7a183bca90a |
| canonical-scroll-stir | 151028013638 | 16669530705 | 28745 | 19 | 0 | 085003f3b46a2e0aa975bca8363a74db64f4c2392cf52da0e1c9ee757443f0ae |
| patch01-native | 151028013644 | 16668878264 | 1957 | 7 | 0 | 839845a6c8ee91e006de5245a4ea88510d04d7f5d736eaebdc0c590e2c25be80 |
| stage01-canonical-full-year | 151028013678 | 16669397576 | 161662 | 8 | 0 | f604e42221e00e720ac7f549c6ff041b91736dab779ff7716c984931f285ca52 |
| canonical-ordinal-correction | 151028013684 | 16668909200 | 3511 | 14 | 0 | c56c824b4c42d73f4f752657f25f933c298f689e6f1e90712d0f23a3e4d1ec64 |
| Year neighbors | 151028013736 | 16668838242 | 3306 | 10 | 0 | 6b7d766626cc246c5178b58a02c8b2de9755be43319dc511f89b6966358ddcd8 |
| stage04-discovery02 | 151028013829 | 16668949120 | 2807 | 10 | 9 | 5f48e7c224fa18ac7446271aa45476b7660840f04d57439739f5f9dd4b8ae54e |
| stage06-discovery03 | 151028013838 | 16669382199 | 3138 | 11 | 10 | cf81ab7ccaaed6b8c579b95ed6ad177cf59435a30cf3a73cc366476af12a2973 |
| Month endpoints | 151028013880 | 16669303115 | 5285 | 22 | 0 | baf165c27f99b299e3a76e47e58b31d700d96001245c2a06c5ad27374b6e5ef4 |
| stage05-patch02 | 151028013881 | 16669173389 | 2817 | 10 | 9 | 55a4eab110f74b3467c1bc4d19cea810edf2e888009e0df805d46b9d0ff3da01 |
| stage07-patch03 | 151028246470 | 16669072385 | 4369 | 15 | 14 | 4012d1f3aa1de65b64f748ff9a9b7ae81a9bfe6d97ab054bb889d82e23e09916 |
| Full date | 151028292474 | 16670426242 | 9381 | 10 | 0 | de86f6d1c75cd8e78c0cd5d1c37826def171dc4eb2353715ca953797ca9cafc2 |
| stage08-discovery04 | 151028382027 | 16669750194 | 14942 | 13 | 12 | dd8765927c11595e37372d6c26a7e50b8d06259587aa30ad6e682ffe67d61e35 |
| stage09-patch04 | 151028532322 | 16668329971 | 24930 | 21 | 20 | 0518305fedaf43e7e12166775370f25fc1464183067d99a8c4790397885b2ef7 |
| stage10-discovery05 | 151028632912 | 16668909597 | 6204 | 16 | 15 | 7eaee40672a1608ebb344c3354112e3dd8d4be13573d45f9280697ec697ec9ad |
| stage11-patch05 | 151028774582 | 16669098942 | 6459 | 16 | 15 | 642898fe42b52253b6dcf9904c121052de64427da4d3ce0ab9b2692a5731590a |
| stage12-discovery06 | 151028859326 | 16668889776 | 23243 | 87 | 86 | 488aeeffa000d3e06cf376092d4492bc7881e36c33f370bd835e579c3a3f54b2 |
| stage14-discovery07 | 151028972359 | 16668633853 | 4711 | 16 | 15 | 791a30b35f0925451d8c67a60663b83b38eaab899026ac6c9c7b4359f46704cb |
| stage15-patch07 | 151029127212 | 16668514589 | 3955 | 16 | 15 | 3812f82cf2b8292a26a173df8731427d3335cdc1fb71a6f19314e580f04a7df5 |
| stage16-discovery08 | 151029236511 | 16669760082 | 9912 | 21 | 20 | b110682aa478dee30bae692087b340f71004fd906cb94e6f97a8f3be1ec2d0de |
| stage17-patch08 | 151029400937 | 16669590870 | 10327 | 23 | 22 | 0732ca201016a68159c01bc3c3eafe9504efc2160ab1c7b9e148f0c23cb74617 |
| stage18-discovery09 | 151029492650 | 16669358176 | 12373 | 23 | 22 | 4ca9d8f4756d9347eb03f2a7f2f7d88e63b9a12ddfba0c7b59b5329bbc2ad5e2 |
| stage19-patch09 | 151029636993 | 16669318521 | 14005 | 23 | 22 | f82c50d5f55edc466017946732430db544278257eddc78ea4b7219edfd97aa7f |
| stage20-discovery10 | 151029799482 | 16669368254 | 122583 | 23 | 22 | 307167da7361b4268c10c7051f77a4e12a1308d863b8431ad0136fd6d0cf1860 |
| stage21-patch10 | 151029900604 | 16669099682 | 32556 | 23 | 22 | 3ff419cd30fcd261980449d26299f5dc1ea1c2f7b4f36d0516065da61013a8b3 |
| Cache sequence | 151034017100 | 16670736843 | 3313 | 6 | 0 | 79fb8b4fb40f4738e3544a2bd421d5ffc44c029c53b6f37c9dfe7bef16f258bd |
| stage22-discovery11 | 151039534040 | 16671025976 | 2230 | 7 | 6 | bd423231c060c0b55b5acb6234c167e8906c9464a3187aec54bbebd8566a1a25 |
| stage23-patch11 | 151039613468 | 16671230514 | 1368 | 5 | 4 | 9e402c5ef8011470f30e83cf77a69929918f6451ac43d3c20efbf8cb3fc8201b |
| stage24-discovery12 | 151039689291 | 16670613950 | 2450 | 9 | 8 | 34f706b74cfaf6038781b35e7cc095a581564e35de02380bdc83a27543345a6f |
| stage25-patch12 | 151039756791 | 16670682353 | 3006 | 11 | 10 | 4ef4ef90989e981307bf61fbdd553882864eb8634c1733b89cd9db6a87dbf60d |
| stage26-discovery13 | 151039851826 | 16670737024 | 4852 | 14 | 13 | 0f18e53a8a6b5cfbe1e6912f1f8ff07d9ea7a737924157fddb402dc092705a2c |
| stage27-patch13 | 151039903627 | 16671230668 | 3978 | 11 | 10 | 3c03f7544f97d2f189669f98932ca1e2eb42ec1f3f8f77b2526f73cae2800ef9 |
| stage28-discovery14 | 151039973447 | 16671445137 | 28840 | 29 | 28 | 92e2d3d1f25a80243c7d81cdf9d9b65bee39839c4d205aaf9549663d4bd7bee1 |

Verify the acceptance successor against the tested tree and the exact 13 acceptance paths before integrating Stage29 Patch14.
