STAGE30 ACCEPTANCE — DISCOVERY15_NEGATIVE_GATE_SIGN
Date: 2026-12-05
Branch: Object-Pascal+Português

Decision
Stage30 is ACCEPTED on exact verification SHA:
843c80187b2587124e8e2c1c3c4e5f1d7734ef7f

The accepted Stage29 baseline immediately preceding the discovery was:
1008a6f059108d6bd5a1377b16fc6100e7302b7e

Native execution
- Workflow run: 47523193081
- Job: 145683834812 (stage30-native / stage30)
- Conclusion: SUCCESS
- Exact head SHA: 843c80187b2587124e8e2c1c3c4e5f1d7734ef7f
- Tree SHA: 902690a29d352eb14bd5da82f3e172f6dc7a4965
- Parent SHA: cd3ef209ef3c81a1bfccb6bb2b60ebd24baf8052
- FPC: 3.2.2; 693 lines compiled.

Contract results
- 568 expected rows; 568 actual rows; mismatches=0.
- SIGN 17; COMPARE 289; MOD 68; DIV 68; divisor gates 2.
- UInt32 conversions 17; Int64 conversions 17; signed multiplications 68.
- BigFromInt64(Low(Int64)) equivalence 1; invalid decimal parses 4.
- actual.tsv and expected.tsv are byte-identical; oracle-diff.tsv is empty.
- Expected-red negative gate: exit 217; ERangeError present.
- LIVE_BIGINT_NEGATIVE_GATE_SOURCE_LOCK=PASS.
- Frozen BigInt.pas blob: 6f7333e514a0dc2d6af0f0cbaaade230f372f189.
- Frozen NormativeOracle.pas blob: cccddafdf05bc2eb409b060e6f873331b9e24d49.

Artifact audit
- Artifact ID: 15933604212; size: 12,252 bytes.
- GitHub artifact digest / downloaded outer ZIP SHA-256:
  0b7e2086cbdce3bd3c7c215a04fb6617a75a1ded9c50185391e1fe9f1103ac4e
- Outer ZIP CRC: PASS, 16 members.
- Inner bundle SHA-256:
  8745bbbf28538dec6056103c8ca728c93397a1d9048eb773f6e14adc127a8fec
- Inner ZIP CRC: PASS, 13 members.
- Manifest: 12 entries, all 12 hashes verified.
- Artifact's actual/expected TSV equality verified independently after download.

Related exact-SHA regressions
- Stage01 Native: run 47523193130, job 145683835090, SUCCESS.
- Stage01 artifact: 15933639233, size 4,053 bytes, SHA-256 d4f94f4b61bcfb22180858ac91f64e8531c8107b444b57c3e11d3817689a39dd.
- Every emitted Stage01 exit marker was 0; static UTF-8 labels 7/7; full-log UTF-8 labels 12/12.
- Canonical Names Lock: run 47523193084, job 145683835013, SUCCESS.

Harness corrections before final acceptance
1. Stage30 runner required HEAD^; the reusable workflow checkout was shallow. Set fetch-depth: 0.
2. FPC compiler flags -Fu, -FE, and -FU require paths attached to the flags. Corrected the command to the established joined-path form.
3. The probe wrote the OK prefix before evaluating a throwing conversion. It now computes UInt32/Int64 values before writing the success row.
These were test/workflow defects. The production BigInt.pas and NormativeOracle.pas blobs remained unchanged.

Scope
Stage30 discovery is complete and accepted. No merge, main change, release, or publication occurred.
Stage31/PATCH15_NEGATIVE_GATE_SIGN is the next planned stage (frozen plan row 31).