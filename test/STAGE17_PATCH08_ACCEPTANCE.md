# Stage17 Patch08 acceptance — 2026-12-05

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH

Verdict: **ACCEPTED_NATIVE_PATCH**. This accepts only the isolated one-based-to-zero-based Patch08 rank correction. It does not accept the complete visible-drop recurrence or full Stage01.

## Tested source and accepted prerequisites

- Tested commit: `db4059e8e95f6710feee4230dde3cece651144b1`
- Tree: `9b3d492cc388d6fbf4d034d42c7e00173578bc13`
- Parent: `39bcfc38a83d993552329984e518fb903391d24a`
- Ref: `refs/heads/Fortran+English`
- Stage16 prerequisite: `ACCEPTED_NATIVE_OBSERVATION`, tested SHA `e13e3d42e60e2406613623dd1ef8fa527f315feb`, acceptance blob `a8896645e8adfb4ec9596c2801af67c533bcb23e`.
- Stage16 accepted-state regression on this SHA: run `47530725851`, job `145708399719`, completed/success; artifact `15937775155`, SHA-256 `83664d9cafe83ed926e0f0f142805e8e227c3425b9d99a1718f29f979ccd8e08`, ZIP CRC PASS, manifest **20/20**.
- Stage15 accepted prerequisite remains tested SHA `62db3afa469f23e0dca74cc7f84675d9b9742389`. Its regression on this SHA: run `47530725851`, job `145708301793`, completed/success; artifact `15937800411`, SHA-256 `4fac16cf37d0ebd4099e329955aca4e46a4b0ffc74d729faaf66cd4125c5d4d3`, ZIP CRC PASS, manifest **15/15**, oracle self-test **12/12**, sentinel **1/1**, real grinds **11/11**, exact rows **11/11**.
- Stage16 source, contract, test and oracle were unchanged from their accepted tested SHA. Patch08 is implemented in a separate module.

## Stage17 Native and independent oracle

Main push run `47530725851`; job `145708553987` (`stage17-patch08 / stage17-patch08-native`) completed/success.

- Compiler: GNU Fortran **13.3.0**
- BigInt compile exit: **0**
- Stage16 unranker compile exit: **0**
- Patch08 module compile exit: **0**
- Native probe compile exit: **0**
- Native exit: **0**
- Independent oracle exit: **0**
- Native stderr: empty
- Native output: **720** exhaustive order rows and **8** signed/arbitrary-precision edge rows
- First exhaustive input: v=1, oneBased=1, rank0=0, identity permutation
- Last exhaustive input: v=720, oneBased=720, rank0=719, reverse permutation
- Rank bounds: PASS; ranks -1 and 720 rejected by the accepted checked unranker
- Oracle self-test: **10/10**
- Normative outputs: **720/720**
- Divergence from Stage16 legacy offset: **720/720**
- Signed/large-integer edges: **8/8**
- Native resource: 0.00 seconds, MAXRSS 2,556 KiB
- Oracle resource: 0.03 seconds, MAXRSS 12,388 KiB

The implementation explicitly applies the Patch08 chain: oneBased = regularMod(v - 1, 720) + 1; rank0 = oneBased - 1; then calls the accepted zero-based unranker. The independent Python oracle builds its own 720 lexicographic permutations and does not import or parse Fortran source.

## Stage17 evidence artifact

- Artifact ID: `15937540643`
- Name: `fortran-stage17-patch08-native-db4059e8e95f6710feee4230dde3cece651144b1.zip`
- Size: **10,280 bytes**
- GitHub upload/API digest and independently downloaded archive SHA-256: `55c0c72a996bf855bf0b3a2bd53b489546fbd532316ca5f80588a59a0c2a59c9`
- ZIP CRC: **PASS**
- Manifest: **22/22**, independently verified
- Embedded source commit, tree, parent and ref match the tested source.

## Canonical Names Lock regression

Canonical push run `47530725794` targets the same branch and exact tested SHA. All **8/8 required jobs** completed/success, with logs and artifacts tied to the exact SHA:

| Required job | Job ID | Result |
|---|---:|---|
| verify | 145707087500 | success |
| native-compile | 145707087383 | success |
| patch01-native | 145707087654 | success |
| stage01-gate-cache-structure | 145707087511 | success |
| stage01-full-test-gate | 145707087456 | success |
| canonical-ordinal-correction | 145707087601 | success |
| stage01-canonical-full-year | 145707087674 | success |
| independent-seal32-full-unrank | 145707087646 | success |

Key outputs: extreme boundary **6/6**, invalid-input rejections **13/13**, cache structure **215 assertions**, entrypoint gate **58/58** (entrypoint only, not full Stage01), full-year **4,399/4,399 month IDs, 21,995/21,995 fields and 17,596/17,596 rank IDs**, reverse endpoint brute comparison PASS.

Five relevant canonical artifacts were independently downloaded; SHA-256 matched GitHub API/upload digests and ZIP CRC passed:

| Artifact | ID | SHA-256 |
|---|---:|---|
| Patch01 Native | 15937087199 | `86ba872389e2ebd6c6f4cabf009448a571b73322c2500129a552c5e08c08e128` |
| Cache structure | 15936763949 | `6c1fafb17d81fadef010e4bfee149cb8e92088960ba40514fef4bc98dfc88af9` |
| Ordinal correction | 15937211675 | `63840113fe89ce8b4efdf6affed3c87a3d634bae7565fc0f36efde91b461fbf5` |
| Canonical full year | 15937585471 | `7380032085209f3375a8873c76642a51d2f0d12af768fc001e5ef2bd4bbd9102` |
| Seal32 reverse endpoint | 15937087261 | `dc90acb6d7f3130453f1b06d4359156e4912d687a2343789c486fd0bbcaf40b8` |

These five regression artifacts do not contain internal manifests; their ZIP CRCs and API digests were verified, and the relevant job logs pin the tested SHA. The canonical run was still `in_progress` at the snapshot only because two LEGACY diagnostic-only jobs remained in progress. Six LEGACY diagnostics had failed, two had succeeded and one had been skipped; none is one of the eight required canonical gates.

## Main-chain regression and non-claims

- Stage04–Stage12 plus Stage14 Native regression jobs: **10/10 completed/success**.
- Stage13: skipped by its exact-SHA guard, as intended.
- Stage15, Stage16 and Stage17 Native jobs: completed/success on the exact tested SHA.
- The main run remained `in_progress` at the snapshot because independent full-date differential job `145707377470` was still running. That job is not a Stage17 contract or Native-job prerequisite; no result is claimed for it.
- Full Stage01 remains **NOT ACCEPTED**.
- No Stage18 specification was found in the repository's current DEVELOPMENT_STAGE, README, development history, test or source listings. Do not invent a new stage or recurrence. The next action is to recover the next defined step from the original project plan.
- No merge, main-branch update or release is included in this acceptance.


## Final run-status addendum — 2026-12-05

- Canonical run `47530725794` subsequently completed with overall conclusion **success**. The eight required canonical jobs remain **8/8 completed/success**. All LEGACY diagnostics also reached terminal states: eight failed, two succeeded and one was skipped; these diagnostics are non-gating and did not affect the run conclusion.
- Main run `47530725851` remains `in_progress` solely because independent full-date differential job `145707377470` is still running (at the last check, step 8, boundary contexts, was in progress). All Stage04–Stage17 jobs, including Stage15, Stage16 and Stage17 Native, are completed/success. No result is claimed for the independent full-date job.
