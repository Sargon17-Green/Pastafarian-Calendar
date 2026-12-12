# Stage26 Discovery13 bounded Native observation

Accepted on 2026-12-12 for Fortran+English. The historical selector produced the prescribed raw residues, including the expected frequency imbalance. This acceptance covers the standalone observation on the specified vectors. Full Stage01 remains NOT_ACCEPTED.

| Identity | Value |
|---|---|
| Tested commit | 1f4e78127e8faaea5d1264c7c9559a1f9a077ff1 |
| Tested tree | c0443fe4f13a45a0bc30fed42a03bab1a5c78817 |
| Sole parent | 194452a1be8c30e3c0dea24eaf657e9899592ecb |
| Branch | refs/heads/Fortran+English |
| Main push run | 48987807358 |
| Canonical Names Lock | 48987807236 |
| Native job | 150685010065 |
| Evidence archive | 16623727743 |

## Reproduction and correction

The integration at 194452a1be8c30e3c0dea24eaf657e9899592ecb descended from the Stage25 acceptance commit cab53cae00ab92f3908b1996f36d25140bca3f2f. Push 48977918561 failed at job 150655408954 before compiler installation. Artifact 16620015803 was 933 bytes with SHA256 6635a9d11b67419ee1f76db559d084b3309f5ed287466200b545d3884cff58e8, CRC 5/5 and manifest 4/4. The expression `HEAD^^{tree}` resolved to the parent tree. The expected tree belonged to tested Stage25 commit 81b4291e8f9a7bf8f4c0484cc76152b28320e037.

The repair used explicit commit and tree pins. Only the Stage25 and Stage26 workflows changed. A reduced Git fixture reproduced the mismatch and passed both corrected preflights. It rejected 29 negative controls. Remote preflight verified the ancestry, both 14-path inventories, two repair paths, 13 pins and whitespace. All 23 source SHA256 entries were independently checked against the tested files.

## Native and differential evidence

GNU Fortran 13.3.0 with F2008, warnings as errors and runtime checking compiled the probe. Python 3.12.3 generated fixtures and audited output. All four commands exited zero with empty stderr under a 60-second timeout and 512 MiB virtual-memory cap per command.

| Command | Seconds | Peak RSS in KiB |
|---|---:|---:|
| Fixtures | 0.03 | 12232 |
| Compile | 1.85 | 24864 |
| Native | 0.04 | 2432 |
| Oracle | 0.04 | 13388 |

An independent integer replay reproduced every fixture and every Native output byte, including `END 5840`. The small-ring comparison stepped through the ring explicitly. The full-width comparison used the two boundaries of the rejected suffix. The oracle rejected three corrupted streams.

| Inputs | Rows | Starts above limit | Different selections |
|---|---:|---:|---:|
| Exhaustive rings of size 1 through 20 | 5740 | 886 | 742 |
| Ten counts at M = 2^127 − 1 | 100 | 28 | 20 |
| Total | 5840 | 914 | 762 |

All 210 small-ring histograms matched the quotient and remainder formula. Of these, 144 were uneven. A rejected start can produce the same final selection as the raw residue. No claim of statistical uniformity follows from deterministic directional stepping.

| File | SHA256 |
|---|---|
| fixtures.txt | 196828e37d10fdc0b9198982546682375aad0a000ce3c98bbc4387fc8cbd6465 |
| native.stdout.txt | 6dbb5b5b9e07ef736a8cd2c107b1c6c149a23fa4842a6aed73d27a9d9feb8c07 |
| oracle.stdout.txt | 14dfc9f739b84656e023ef1f42811704c1398ccf438803f47272bcda8cb184fa |

The job reported `STAGE26_NATIVE_EXPECTED_RED_GATE_PASS`. The original local oracle label remains in its pinned JSON. The remote job identity and logs establish where that output ran. The Stage26 archive SHA256 matched the upload log and API. Its 32 entries passed CRC and its manifest verified all 31 payloads.

## Regression and provenance

Main completed with 27 successful jobs and the intentional Stage13 skip. Stages 16–21 passed Native and oracle checks. Stages 18–21 retained compiler warnings in their own archives. Stages 22–25 verified accepted sources and skipped Native execution. Stage25 verified nine acceptance paths and the two repair paths, with 11 CRC checks and 10 verified manifest entries. The independent full-date check matched 36 cases and 180 fields. The two cache modes matched 48 calls and 240 fields.

All eight required canonical jobs succeeded. The 11 non-gating diagnostics had eight failures, two successes and one skip. The year comparison matched 4399 month IDs, 21995 fields and 17596 rank results. Seal32 matched 4399 IDs and five fields. Cache structure passed 215 assertions. The 58 entrypoint assertions cover only the entrypoint.

The following 32 downloaded archives matched GitHub sizes, API SHA256 digests and upload logs. All 538 ZIP members passed CRC. Of the checked manifest entries, 438 matched. The only mismatch was the known Seal32 self-entry in 16622482129. Its digest matches the first two lines written before hashing the manifest itself. All nine payload hashes matched. The acceptance successor excludes the manifest from that automatic workflow's input and checks the resulting hashes. Local reconstruction twice yielded the same nine entries and rejected tampering. This does not modify the original archive.

| Check | Job | Artifact | Bytes | Members | ZIP SHA256 |
|---|---:|---:|---:|---:|---|
| canonical-scroll-stir | 150675214732 | 16622079572 | 28745 | 19 | 66981f64f7f99bc36f909bf2e61db7cdd7940de705a88f569cace2e31848434b |
| Month endpoints | 150675214913 | 16622501929 | 5288 | 22 | 75c50fd1e9b3e4b3f8879db9d382a30c66ff97b81b5333946d9ccbe7f3230580 |
| Year neighbors | 150675214916 | 16622786717 | 3306 | 10 | f32e6785e1e3fcab62c675efbcf9bed72f0ebf3837a099e977e53dadcc60eeed |
| stage05-patch02 | 150675215008 | 16622466754 | 2818 | 10 | e026695c9116b53004c54bf1f6eea11bd01dc6dd4e0e1d3563cdd1d57d56185e |
| stage06-discovery03 | 150675215035 | 16622153917 | 3136 | 11 | 86bfffadb8b6673a4f1841623b2890e904a0bc062c4dfe6c323c47bfd6c1ac90 |
| stage04-discovery02 | 150675215095 | 16621913599 | 2805 | 10 | 7b82ea834cdf02fa04de8e9602102cc646f9e79f3b606d128f87cc607cf42582 |
| Full date | 150675505912 | 16622673997 | 9381 | 10 | e235fa1deef55285942af07dd39d30fa9831c05dfb56dd51d0a31ad22b4fd90b |
| stage07-patch03 | 150675510295 | 16622616800 | 4367 | 15 | ac02a69cb7d2c3bf719af45b728282e528fc71017d1f107bc38279b8e13f440b |
| stage08-discovery04 | 150675729489 | 16622691606 | 14941 | 13 | f5a7a836b49a5cf48d1477d6fbb16a90a409374b80beb0db84f8876f77b1c135 |
| stage09-patch04 | 150676193307 | 16622512495 | 24931 | 21 | c88581b285b142bb7d93172b398d02ac79250554803c2b48b03bd3550af62bca |
| stage10-discovery05 | 150676382804 | 16622846163 | 6201 | 16 | 026854d2fc9613f10243d52bbc8248ead0c0b9c9ca8209ac3ed5d6302728f63a |
| stage11-patch05 | 150676486611 | 16622567010 | 6458 | 16 | cdf87cabf5491623ea8b822b90299c456cd483188e3b2098edb236df2b9d9874 |
| stage12-discovery06 | 150676575790 | 16622214399 | 23249 | 87 | 8feb2102bfa6417344e457c8125a0b8d586a4057c5fffd01ee6aba487b533984 |
| stage14-discovery07 | 150676661638 | 16622299024 | 4714 | 16 | a29170c870229a562665cd6cb50f5722ee951cd48cfacfbbaf950b8ef3bbf649 |
| stage15-patch07 | 150676944326 | 16622397720 | 3956 | 16 | 18043c049b3420354f295a73a9d9c10b571b6c0e275680ea4b3c2c89f338b55c |
| stage16-discovery08 | 150677058995 | 16622662645 | 9913 | 21 | 51c88d219583f69de3d214fcafc3bdbbc1d2f935edcf499fad524d4a4b394d2c |
| stage17-patch08 | 150677241206 | 16622602377 | 10327 | 23 | d3e2a5b93b8a0488e37545c63502a165b31b30d8071c760b5afc6cb2f2e71edc |
| stage18-discovery09 | 150677494724 | 16622452838 | 12375 | 23 | 067da341a22597361cd84624e7929206b485747a3f8da96b885a996cdf21fa18 |
| stage19-patch09 | 150677675963 | 16622233442 | 14007 | 23 | c0123592f3dbcb8139d7a4e005808fd88231ee7a238db451900b924fabeff879 |
| stage20-discovery10 | 150677845599 | 16623040853 | 122587 | 23 | b68f02a04359d2232de8236bedb729731080dd87ec4aca76120ea9eb6560a1db |
| stage21-patch10 | 150678009189 | 16622233555 | 32554 | 23 | 49b3127415ed30138314a4d2bc8332d94823f00bb20810f2f7db2da3a7059d2d |
| Cache sequence | 150680620481 | 16623916509 | 3313 | 6 | a79ef1fcca2556d11cd4b51400cfab2d62fb03f8ce86bdc8ee3a5160c51c5749 |
| stage22-discovery11 | 150684746462 | 16623292593 | 2229 | 7 | 9293778e305d36cf901d795949af4f0c018d664f71f5c279e4b9ecd56ede8c17 |
| stage23-patch11 | 150684808803 | 16623886908 | 1365 | 5 | 26bfe772d3093daa79051413a00554b5f60c4c2ee28ba0b91242114cd7c015ab |
| stage24-discovery12 | 150684865721 | 16623906364 | 2448 | 9 | 464589f1dc2337870360cf8f4613bbf29685df7a7f6a889cbc223a94de3854ca |
| stage25-patch12 | 150684945916 | 16623202592 | 3008 | 11 | ea8b180d439fd497ba4d40896e1473ff2defa386aea1e77fda1351e1cfa595fb |
| stage26-discovery13 | 150685010065 | 16623727743 | 36336 | 32 | dd4926173588e3fbb6d288c1fd0930ca4e053836e5171f753e6fb2f76b9cf666 |
| canonical-ordinal-correction | 150675214238 | 16621574375 | 3512 | 14 | df5ffa6f929e8c6c53cec28d85de844c3b9f0b24e2286cc127e007cab72916b6 |
| independent-seal32-full-unrank | 150675214307 | 16622482129 | 22994 | 10 | 16c00f1fea80ba86d1045cb871a8d5a6d85c8dbaca34036c328a3297b72b1761 |
| stage01-canonical-full-year | 150675214345 | 16621769440 | 161665 | 8 | 87351d3a8bae49e4ca4fa3ba424aaaf5ceeda6dba760a272c55fe69ede5db2e8 |
| stage01-gate-cache-structure | 150675214393 | 16622826533 | 1255 | 1 | 67d0e6e471ebfc032c8929768d243d5c973fceda3d0af5df2ade94b663f301fa |
| patch01-native | 150675214400 | 16622751962 | 1956 | 7 | 72ab0a56bd40b066bbb60a1bd9c1bd01c442da6ca3e3c893362b6ac296fa3f3e |

The current implementation prompt (version 3) was recovered as 157280 bytes, SHA256 f40822d8e1683cd6ea60c2d86fcee66db676b08a3c6216e6f319ac7c92c77fc2. Its relevant text at lines 758–769, 959–985, 1269–1271, 3440–3441 and 4026–4047 matches the parsed version 1 passages. Historical byte identity is unproven. The independent full-date evidence still reports `source_bytes_verified=false`.

The acceptance successor must prove its exact parent, changed paths, record and unchanged tested sources. Verify its automatic checks without manual dispatch. Stage27 Patch13 is the next canonical stage. No Patch13 implementation or full recurrence is included here.
