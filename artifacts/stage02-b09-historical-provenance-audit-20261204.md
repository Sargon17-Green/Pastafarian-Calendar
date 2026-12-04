# Stage02 B09 — historical provenance audit

Date: 2026-12-04  
Project: `PC-BRANCH-WAT-SPANISH`  
Branch: `WAT+Español`  
Gate status: `PARTIAL_NOT_ACCEPTED`  
Scope: historical evidence inventory only. No production source, Stage03, main, merge, or release changes.

## B09 acceptance contract

B09 can be accepted only when all of the following are evidenced:

1. The original historical archive `WAT_Espanol_Stage02_Discovery01(1).zip` and its contemporaneous manifest are identified. A newly assembled archive must be labelled reconstructed and cannot be represented as the original.
2. The outer ZIP SHA-256 and CRC are verified; every archived member is enumerated and matches the contemporaneous manifest.
3. The source file in the archive is tied to an exact Git commit and Git blob, with an independently recomputed raw SHA-256.
4. Native evidence is tied to its exact run/job/log/artifact where it was CI-produced. Local JSON evidence is labelled local evidence and is not upgraded to CI evidence.
5. Independent mathematical/differential evidence is tied to the same source blob and its own output hashes.
6. No Stage02 acceptance or Stage03 opening is inferred from a partial provenance pass.

## Historical source and local evidence — 2026-11-04

The source file recovered from the Library/Conversation file set is `wat_es_normative_selector_062552c.wat` (37,478 bytes). Its independently computed SHA-256 is:

`2a8ff56939bd25986a8ef7c062d9c99dc18ea11f5a860b1e22d1df956e42cc42`

Its Git blob is `2b67a790162f9e0e08644d501a90344e2d3b1c0d`. The exact repository path `tests/normative_selector.wat` at commit `8f5c14332f811fffe96f6701b9260c7b5e91dc5d` returns that same Git blob. Thus the recovered source bytes and the historical repository object are linked.

The historical Native evidence JSON is 6,668 bytes, SHA-256 `23c88c62a874991358d42fa640f0fa5bda8a23a2551623993169cef257bd4b70`. It records WasmKit 0.1.6, 28 executions, 28 passes, and every recorded case has exit 0, empty stderr, and no timeout. **The same JSON explicitly records `semantic_stage02_pass=false`.** The only GitHub Actions run found on source commit `8f5c143...` is run `41776084073`, whose sole job is `verify`; there is no Native job or Native artifact associated with that commit. Therefore 28/28 is verified historical local evidence, not a CI-backed Native acceptance.

The separate integer-oracle JSON is 691 bytes, SHA-256 `156b27c1843206b92e38c1838827c1249c319810a0c2c0805c73a17adbeae4c9`. It records 35,088 toy cases, 7,262 rejection cases, maximum 546 rejection steps, production boundary calculations, and `result=PASS`.

The differential runner `stage02_differential_native.py` is 8,976 bytes, SHA-256 `500dca61c22131374834df7feeb3dfccfdc67a4cce8b6d5a2388f9b59358c426`; it pins the same source blob and SHA-256. Its result JSON is 35,459 bytes, SHA-256 `51461964a87829a7a1f4976b4236b312761d7421184af7db2f6e847b978f8e4e`, and records 35/35 positive cases plus a passing negative control. All 36 recorded results have exit 0, empty stderr, and no timeout. These are historical local differential artifacts; no matching GitHub run/job was found for them.

## CI-backed historical evidence — 2026-11-23

GitHub Actions run `45087126165` completed successfully on commit `d05ce85128ab0eabcf4f1b1712f3c97da35886a7`, with two successful jobs:

- Job `137408195637` (`wat-stage02-semantic`): the job log records 111 Native WAT cases and 83 exact independent BigInt oracles. The log records source SHA-256 `18e2c15a142b3a262ff38a1e084d86bdc1a139ce030b0318f279dbcdb23f8980`. This job did not upload a separate artifact.
- Job `137408195912` (`wat-stage02-calendar-runtime-trace`): three trace cases passed; observed event counts were 46, 54, and 70; all required seals were observed and none were missing.

The trace artifact is `14779309057`, 66,834 bytes, SHA-256 `2a3d163485b610a49290a087624b27514ef83c3543005e361ee39b2fc3b170ba` as recorded in the historical result. The downloaded ZIP passed CRC validation. Its identity records project, branch, commit, run, and attempt. Its `source.json` identifies the original oracle WAT blob `70267bb5730678f81d6138a2224d6b8d9a193eb8`, raw SHA-256 `0947ed11e8c4245ee367ebb659780bfb2e297c9dd950e018ed875f11382eda1f`, and labels the instrumented module as a non-normative copy.

Crucially, the artifact's `native-results.json` explicitly records:
- `independent_rank_oracle=true`
- `independent_five_field_oracle=false`
- `original_stage02_zip_manifest_verified=false`
- `overall_stage02_accepted=false`

This is valid CI-backed trace evidence, but it does not prove the original Stage02 ZIP/manifest or full Stage02 acceptance.

## Original archive search and remaining gap

The September handoff `06_WAT_Espanol.md` names the expected original file as `WAT_Espanol_Stage02_Discovery01(1).zip`. A targeted exact-name search in the selected Google Drive account and in Library/Conversation did not return that ZIP; it returned the handoff references and separate source/evidence files. This search is not proof that the ZIP is absent from every account or external location.

The original ZIP and its contemporaneous manifest therefore remain unverified. The 2026-11-04 local evidence and the 2026-11-23 CI trace artifact are preserved as distinct evidence classes; neither is silently substituted for the missing original archive.

## Decision and next action

`B09=PARTIAL_NOT_ACCEPTED`. The source blob, local Native/differential records, and the 2026-11-23 CI trace artifact have useful verified provenance, but the original Stage02 archive/manifest gate is still open.

Next: provide the original `WAT_Espanol_Stage02_Discovery01(1).zip` and its manifest, or explicitly authorize a **new reconstructed provenance bundle** labelled `RECONSTRUCTED_NOT_ORIGINAL`. The latter would preserve the recovered source and evidence with new hashes, but would make no retroactive claim about the missing original ZIP. Until that decision/evidence exists, Stage02 remains NOT ACCEPTED and Stage03 remains NOT OPENED.
