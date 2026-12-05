# B09 reconstructed provenance record — 2026-12-05

Project: `PC-BRANCH-WAT-SPANISH`  
Branch: `WAT+Español`  
Assembly baseline HEAD: `8ce1d1c400dcc54343ca0f652a3052aeb29d7201`  
Disposition: `RECONSTRUCTED_NOT_ORIGINAL`  
Owner authorization: explicit approval on 2026-12-05.

## Decision boundary

The owner authorized creation of a new reconstructed provenance bundle. The archive is explicitly **not** the historical `WAT_Espanol_Stage02_Discovery01(1).zip`; no byte-equivalence or retrospective historical claim is made. The original contemporaneous manifest remains unrecovered. The newly created `MANIFEST.json` is dated 2026-12-05.

## Reconstructed bundle

- File: `WAT_Espanol_B09_RECONSTRUCTED_NOT_ORIGINAL_20261205.zip`
- Size: 89,800 bytes
- SHA-256: `389f9be2c8ec6cc0c2f4b95f877409c9817a2acac3764b00abfbbd86bda8ef20`
- ZIP member CRC test: PASS, 11/11 members.
- File-level manifest: 10 entries, each with size, SHA-256 and CRC32.
- Manifest SHA-256: `d4f1c79a2f40e85e7756dc217cadda5c409aa264b8df8767e9773f3f18aa5fca`
- External receipt: `artifacts/stage02-b09-reconstructed-provenance-receipt-20261205.json`
- Manifest copy: `artifacts/stage02-b09-reconstructed-provenance-manifest-20261205.json`

The included standard-library verifier completed PASS. It checks the package file set, each manifest size/SHA-256/CRC32, the source Git blob and raw SHA, local Native/oracle/differential records, and the included CI trace artifact. It does not rerun Native tests.

## Preserved evidence classes

1. Recovered selector source: `tests/normative_selector.wat` at commit `8f5c14332f811fffe96f6701b9260c7b5e91dc5d`, Git blob `2b67a790162f9e0e08644d501a90344e2d3b1c0d`, raw SHA-256 `2a8ff56939bd25986a8ef7c062d9c99dc18ea11f5a860b1e22d1df956e42cc42`, 37,478 bytes. GitHub contents API returned the same blob at the pinned path.
2. Historical local WasmKit 0.1.6 JSON: 28/28 records pass, but the same JSON explicitly says `semantic_stage02_pass=false`. It remains local evidence, not CI.
3. Independent integer oracle JSON: PASS, 35,088 toy cases, 7,262 rejection cases, maximum 546 rejection steps in one case.
4. Historical local differential runner/output: exact same source blob and raw SHA; 35/35 positive cases plus passing negative control; 36 result records.
5. CI run `45087126165`: semantic job `137408195637` records 111/111 Node WebAssembly via WABT cases and 83 numeric-oracle entries on a different source SHA (`18e2c15a...`). The WasmKit-native job `137408197371` was skipped.
6. Trace job `137408195912` and artifact `14779309057`: three trace cases passed; the included artifact has complete trace seals but explicitly records `independent_five_field_oracle=false`, `original_stage02_zip_manifest_verified=false`, and `overall_stage02_accepted=false`. Its source is a separate oracle blob and instrumented copy, not the recovered selector blob.

## Gate disposition

- B09 reconstructed collection: assembled and independently verified as `RECONSTRUCTED_NOT_ORIGINAL`.
- Historical original ZIP/manifest gate: `NOT_SATISFIED`.
- B09 is not labelled historical-provenance PASS.
- Stage02 remains `NOT_ACCEPTED`; Stage03 remains `NOT_OPENED`.
- No production WAT, bootstrap, stage marker, main, merge, or release was changed. No Native rerun or CI dispatch was made.

This record preserves the owner-approved reconstruction without silently substituting it for the missing historical delivery.
