# Stage29 Patch14 bounded Native acceptance

Accepted on 2026-12-13 for Fortran+English. All 2614 previously unsupported
valid wide requests now return the specified rank. Patch13 supplies all
short results unchanged. The detour advances on the assembled word and
retains the exact rejection count. The contract covers a supplied stream.
Full Stage01 remains NOT_ACCEPTED.

| Identity | Value |
|---|---|
| Tested SHA | c4686a7cc24bfcf52c4fd42326d0123e0d06eec4 |
| Tested tree | 15621b30c8ca2593d1eeea764e7a2c7f82d2ff3f |
| Sole parent and Stage28 acceptance | 5a2bdb1da3a8bd4ed5bbc21e555e1b6973d4fb17 |
| Ref | refs/heads/Fortran+English |
| Main push run | 49107034208 |
| Canonical Names Lock | 49107034185 |
| Native job | 151067884879 |
| Artifact | 16674368565 |
| ZIP SHA256 | 15e8d49419bacf32ed4b8b4a16b399a5ee75ee6af2c6d02cee13a463c939016d |

## Evidence and scope

The Stage28 acceptance successor passed runs 49104086983 and 49104086941.
Job 151057615798 confirmed the accepted-source skip with ZIP 16672458942.
All 17 tested paths, 13 acceptance paths and 26 source digests matched.
The Stage29 preflight then verified the parent, tree, 18 changed paths,
17 pinned blobs, 29 source SHA256 values, dispatcher calls and whitespace.
The 160305-byte ZIP passed 29 CRC and 28 manifest checks. Job 151067884879
on page two of the main job list emitted STAGE29_NATIVE_PATCH_GATE_PASS.

| Set | Short | Wide | Invalid | Wide rejections | Ranks above M |
|---|---:|---:|---:|---:|---:|
| Stage28 inputs | 554 | 2614 | 44 | 489 | 1793 |
| Additional boundaries | 140 | 2514 | 36 | 393 | 2277 |
| Total | 694 | 5128 | 80 | 882 | 4070 |

All 5902 cases and the end marker matched byte for byte. The 1886146-byte
Native stream matched both the independent reverse-Horner and bisection
oracle and a separate BigInt reconstruction of all 5903 lines. The prefix
reproduced the Stage28 fixture, observation and wide reference digests.
The oracle checked 2952 small spaces literally and rejected 56 corruptions.
Four additional externally mutated streams were rejected during preparation.
The widest base-two construction needed 1064 digits. The largest tested
offsets needed 1064 bits backward and 1063 bits forward.

GNU Fortran 13.3.0 compiled with F2008, warnings as errors and runtime
checks. Python 3.12.3 supplied the reference. Each command exited zero with
empty stderr under its 60-second and 512 MiB virtual memory limits.

| Command | Seconds | Peak RSS in KiB |
|---|---:|---:|
| Fixtures | 0.04 | 19024 |
| Compile | 3.19 | 31068 |
| Native | 0.85 | 2704 |
| Oracle | 0.17 | 33132 |

| Stream | SHA256 |
|---|---|
| Fixtures | b6ecd1ab5802f00eeb1f457bc70be3ac6d1a45553d1e255b9da194547bcdf302 |
| Native | 2cb0df5d66309ad55eb7e1c6dcd606a3bfadb0fb0e644bb2eeb6b91273d8bb4e |
| Oracle | 92ce8281828b0d5ca9cc82365bedee43b59f919aff19abbf69988719b9668bd4 |

## Regression evidence

Main passed 30 jobs with one intentional Stage13 skip. Stages 22 through
28 verified accepted sources before skipping duplicate Native execution.
All eight required canonical jobs passed. Separate legacy diagnostics had
eight failures, two successes and one skip. Both runs succeeded.

The full-date comparison matched 36 cases and 180 fields with
source_bytes_verified=false. Both cache modes matched 48 calls and 240
fields. The canonical year matched 4399 IDs, 21995 fields and 17596 ranks.
Seal32 matched 4399 IDs and five fields. Cache structure passed 215
assertions. The entrypoint passed its limited 58-assertion gate.

Verified all 48 executed job logs, 44 archives and 594 ZIP members against
the run, checked-out SHA, upload logs, API sizes and digests. The 35 gating
archives below covered 571 members and 448 manifest entries. All 167
distinct source hashes matched Git at the tested SHA.

| Check | Job | Artifact | Bytes | Members | Manifest entries | ZIP SHA256 |
|---|---:|---:|---:|---:|---:|---|
| patch01-native | 151057901562 | 16672804763 | 1955 | 7 | 0 | 6f68b222bf7c5fbd970bdf8e28f01e7ae332d5d51ebb810b461dd9c69782707d |
| independent-seal32-full-unrank | 151057901591 | 16673412003 | 22952 | 10 | 9 | f09d3a674fb3e71b831efc634dfa67aca0439e954f8ce85f728fb241fd8c932a |
| stage01-gate-cache-structure | 151057901630 | 16673555719 | 1255 | 1 | 0 | 316fb5e9d097babd6e5379fbb6b6e9a2503e198d5056564e360970960141bcab |
| stage01-canonical-full-year | 151057901675 | 16672873575 | 161665 | 8 | 0 | 64889b3d5f898330e97d1616c86c4b0b46f8ab77acd3f3c25a4c3928a436d374 |
| canonical-scroll-stir | 151057901690 | 16673436034 | 28745 | 19 | 0 | ef090063974071dc6131ee52f5a2a1526b56ca88fb8a77004de2e48e02412954 |
| canonical-ordinal-correction | 151057901692 | 16673611413 | 3511 | 14 | 0 | 088798032283bb0f5febef2e8cc66ba53693ee448738eff3528037bc8a7fac3f |
| Month endpoints | 151057901867 | 16672689206 | 5284 | 22 | 0 | fe7e4aaa96dfeb94a6bb2a00ab7ad94e4b75151666eb4d7f8cff7d244982a590 |
| stage04-discovery02 | 151057901929 | 16672854770 | 2805 | 10 | 9 | 97ed5b00fc1eb6df26d011e3a05665e82c4276a66c65f0a1b0a63ed152a3456d |
| Year neighbors | 151057901995 | 16673461421 | 3305 | 10 | 0 | 15e390ba2dfc6e41c5feb8c4f9b0a5c30b95db9207a415dc06ce924ef3963ecf |
| stage06-discovery03 | 151057902015 | 16673760599 | 3136 | 11 | 10 | 688963d1f7f220910aac524d40994dd907bed155eea47c66fabd8f4b317ac33c |
| stage05-patch02 | 151057902017 | 16673631171 | 2815 | 10 | 9 | 7fe3bb1c331f707da27ea4c464ed0a6747ce949faef16aa0acdc80d3fccae425 |
| Full date | 151058200086 | 16673688696 | 9381 | 10 | 0 | 4c9776c1968855c7c39c10324c5bd42a68ed0b232f8a96c3fc9b6e79df80fbd5 |
| stage07-patch03 | 151058307905 | 16673626231 | 4367 | 15 | 14 | ba17dc05a2eb728971c2633351c248c2402a7911ae8c5d42ad6a38642e4fc2b2 |
| stage08-discovery04 | 151058523254 | 16672289872 | 14942 | 13 | 12 | 69aeedf6136952dd11a917d43bc4d38d9295feddd746ff5e1983f3a2fec0079d |
| stage09-patch04 | 151058609000 | 16672664076 | 24930 | 21 | 20 | 528ad71bbca149dcf97179211ac5ab481b68ccfb45ec339cbfbbe558e46f6d30 |
| stage10-discovery05 | 151058759190 | 16673197948 | 6197 | 16 | 15 | 89d3d86dc38a3403a3edb130e10ab1c14ae336bec15279871ef8db65682f75ab |
| stage11-patch05 | 151058903920 | 16673580989 | 6453 | 16 | 15 | bde42bc26bd21d6ff5f9672904f9967e7a0f9ec1c8c4863eedc514930adac969 |
| stage12-discovery06 | 151059006242 | 16672788876 | 23246 | 87 | 86 | 40640befcc2f52fb451ff42520792b20b1dd12e6e266f9d0b6e76029a2e4e185 |
| stage14-discovery07 | 151059101226 | 16673083638 | 4710 | 16 | 15 | 4b7e74cc7e2d0649217edfc0c1fb6cac4db4370825f796a13f08f7f8a994d4fd |
| stage15-patch07 | 151059188735 | 16673232083 | 3951 | 16 | 15 | 4ebb54d343968c7dc3700953f3f71b25716a83b613ed411c17f042cd9da57cc2 |
| stage16-discovery08 | 151059355505 | 16673920055 | 9906 | 21 | 20 | 11e5020fc6d8de26169ebe16cf0b245c7f5f711471400ad35d1655b55b705d8c |
| stage17-patch08 | 151059461122 | 16672709276 | 10325 | 23 | 22 | 69e42b210c7d8ae09654f185464fcebefcad257a55ad35ff186b8fb1362495a4 |
| stage18-discovery09 | 151059615823 | 16672749593 | 12373 | 23 | 22 | 49ecaaa79dd338c4af05dd7e98b754a0e7a0dc8dd3792b7ce8efcee57a289013 |
| stage19-patch09 | 151059802815 | 16673034615 | 14002 | 23 | 22 | 65437e9dc671dd3805da5245922b4d6fb0bbc2d3546b17232646a43f5c11c1b1 |
| stage20-discovery10 | 151059919288 | 16672629712 | 122581 | 23 | 22 | a5648e9772789fa7e3bd9972919b6a0d36f5f20bdaf65e10a32a5f47df14cd8e |
| stage21-patch10 | 151060090480 | 16673103282 | 32555 | 23 | 22 | 05cce5a5e4f38ccd94a4ef623882bfa7c5c107d211e93e2caf5db7972cb66bf4 |
| Cache sequence | 151062800088 | 16673964759 | 3312 | 6 | 0 | 079dd907cbdec041088330eebf2a200162355c8e480b856ef9d93c6044820f3b |
| stage22-discovery11 | 151067309309 | 16673559741 | 2230 | 7 | 6 | 53a840eee11c632af058b1f57fad6eb9ef3c54d8f1c37d90f4b7138cf5aeb428 |
| stage23-patch11 | 151067372374 | 16674661340 | 1368 | 5 | 4 | 68088cad1d75f08ac5dc2f10bf94754e543fd4fd011656d43fb291fd35022694 |
| stage24-discovery12 | 151067464790 | 16674237807 | 2448 | 9 | 8 | 18d879d6cac4b2ba63382fc5320726a4c60719751b0113345950e25eb7f7d14b |
| stage25-patch12 | 151067543781 | 16674905478 | 3003 | 11 | 10 | 89605239e9d445f3d6c18591255210ed75f9b735781af95848fec992003e8761 |
| stage26-discovery13 | 151067659601 | 16674502734 | 4850 | 14 | 13 | 364054f96135b0c4489b5d148eb1abb2c8b0d75a17b9d6e556cf376ca02e85dc |
| stage27-patch13 | 151067742897 | 16674202578 | 4016 | 11 | 10 | c56077596dbb7b320522cb37ebb730ea3de689ad214502bd4f9721158cf12b40 |
| stage28-discovery14 | 151067809061 | 16674267440 | 4137 | 11 | 10 | db207da257d4676ee50534861123a2c0e795a31b1599e746cb6616e6cde2446f |
| stage29-patch14 | 151067884879 | 16674368565 | 160305 | 29 | 28 | 15e8d49419bacf32ed4b8b4a16b399a5ee75ee6af2c6d02cee13a463c939016d |

Verify the acceptance successor against the tested source and the exact 14 acceptance paths before integrating Stage30 Discovery15.
