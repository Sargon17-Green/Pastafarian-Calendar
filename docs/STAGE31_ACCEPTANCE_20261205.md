STAGE31 ACCEPTANCE — PATCH15_NEGATIVE_GATE_SIGN
Date: 2026-12-05
Branch: Object-Pascal+Português

Decision
Stage31 is ACCEPTED on exact verification SHA:
4084d248cc695e645de165f482e2dfad2026085f

Native execution
- Workflow run: 47523858507
- Job: 145685867530 (stage31-native)
- Conclusion: SUCCESS
- Tree SHA: 083e740afdc1367f94eaa27d264d22f28fe2b868
- Parent SHA: 843c80187b2587124e8e2c1c3c4e5f1d7734ef7f
- FPC: 3.2.2

Stage31 results
- 139/139 rows; 136 signed divisions and 3 zero-divisor gates; mismatches=0.
- Native probe verified A=Q*B+R and 0<=R<abs(B) for every successful row.
- All three zero-divisor controls raised EDivByZero.
- STAGE31_LEGACY_SOURCE_LOCK=PASS.
- The 568-row Stage30 regression on the same SHA had zero mismatches; the negative-gate control exited 217 with ERangeError.

Artifact audit
- Artifact ID: 15934665894; size: 19,706 bytes.
- GitHub artifact digest / downloaded outer ZIP SHA-256:
  d8afaf8b46842397c8a3bccf59ab472dcaee09d3d12166b8643f28d4ea3cee44
- Outer ZIP CRC: PASS, 30 members.
- Stage30 inner bundle SHA-256: 1a8ed25c62dad83254ce24e60f7e953eeafd8c89daa5a0fd14ae0b6d7c474df7; CRC 13/13; manifest 12/12.
- Stage31 inner bundle SHA-256: 8a14df0345c8453167320c334f2d65898112c95e7c473ae522d54da5012babd1; CRC 11/11; manifest 10/10.
- Both bundles' artifact.sha256 files matched their bundle bytes.

Same-SHA prior-workflow regressions (all head_sha=4084d248cc695e645de165f482e2dfad2026085f)
- Stage01: run 47523858413, job 145685867341, SUCCESS; artifact 15934785779, size 4,052, SHA-256 4ba9165f9989e9cb18bdab3b650f7daed74b0b8bc522f3133c49952f284d3798. All exit markers 0; UTF-8 static 7/7 and full log 12/12.
- Stage02: run 47523858449, job 145685867501, SUCCESS; artifact 15934770773, size 4,507, SHA-256 e94f22697d41c1ecd4312501a5346dcd136032e62b40a9d75e4980e90c73b6cf. Expected-red confirmed; Stage02 exit 0.
- Stage03: run 47523858402, job 145685867354, SUCCESS; artifact 15933894652, size 15,624, SHA-256 4eb7a72256f9abb2c3f0815c30182796775055dcd97df0ae0430c9f3b361d98c. Oracle, TSV, Native compile and suite exits all 0.
- Stage07: run 47523858421, job 145685867287, SUCCESS; artifact 15934665865, size 457,763, SHA-256 032fd0b671acf3a4e2ff7c87a24087ed9a941938697879fe6701dbf23bb682c0. Native exit 0; unexpected mismatches 0.
- Stage09: run 47523858487, job 145685867601, SUCCESS; artifact 15933924541, size 25,714, SHA-256 db512392fb792f91336c18c2a6f9f9d2620b8277a2840713cf6522256a1d93df. 230 normative cells, 224 isolated seeded RED, 6 legacy MATCH, 0 unexpected.
- Stage11: run 47523858377, job 145685867323, SUCCESS; artifact 15934905343, size 290,508, SHA-256 079f5f3a2ad75a83d6c26b99ce35cc482468a4893e00c5d2062151c2db8212fe. 6,300 normative GREEN, 600 isolated seeded RED, 5,700 legacy MATCH, 0 unexpected. Its log explicitly leaves independent acceptance review pending.
- Stage13: run 47523858376, job 145685867198, SUCCESS; artifact 15934401265, size 1,040,109, SHA-256 0e36176c70ba91321b1c6883aa6c5c8475565606d38e6fffd0c22864ab9a0fc6. 19,872 production GREEN, 432 SEEDED_RED, 19,440 legacy MATCH, 0 unexpected. Its log explicitly leaves independent acceptance review pending.
- Stage27: run 47523858398, job 145685867421, SUCCESS; artifact 15934181000, size 1,110,686, SHA-256 6ffa4f3618a3152734b32c2cfabb89370bbfea755d3b64d21ef85b80e12baa77. Stage25/26 regression passed; unexpected 0.
- Canonical Names Lock: run 47523858395, job 145685867201, SUCCESS; no artifact emitted.
- Stage29/Stage30 standalone workflow jobs were SKIPPED on this commit; their relevant checks ran inside the Stage31 Native job, avoiding duplicate dispatch.

Scope
The signed Euclidean API is a separate companion unit. BigInt.pas, PastafariCalendar.pas, and NormativeOracle.pas remained unchanged. No merge, main change, release, or publication occurred.

NEXT: Stage32/DISCOVERY16_YEAR_LIMIT_5778 is authorized by frozen plan row 32.