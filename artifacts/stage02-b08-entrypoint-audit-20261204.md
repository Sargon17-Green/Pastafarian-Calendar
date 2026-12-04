# Stage02 Option B — B08 dependency and production-entrypoint audit

Date: 2026-12-04  
Project: `PC-BRANCH-WAT-SPANISH`  
Branch: `WAT+Español`  
Audited HEAD: `05d9dde399c87e9b2d9c46d49f907dc3a5db77d1`  
Result: `B08_INVENTORY_PASS_PRODUCTION_ENTRYPOINT_ABSENT_BY_DESIGN`

## Current production-source inventory

The tracked `src/` tree contains exactly these three WAT modules:

| Module | Git blob | Exports | Imports |
|---|---|---:|---:|
| `src/monster_bootstrap.wat` | `a803abe599de3b8df4f9ad0afd1136c2442cb2aa` | 10 | 0 |
| `src/source_language_catalog.wat` | `736d4359e56273c985728096e35d21ee289ab9c8` | 6 | 0 |
| `src/wide_integer.wat` | `511e005f4cb47829aeb0d225d590774c64789027` | 20 | 0 |

The bootstrap exports memory, context creation/dispatch, lifecycle/status/token accessors, two metrics, and two tests. Its dispatcher validates the context and advances lifecycle state; it explicitly does not calculate a production date. The catalog module exports only catalog pointers/length and its tests. The wide-integer module exports arena and exact-integer primitives and tests. None exports `calendar_date` or `wide_calendar_date`; none imports another module.

## Calendar engine and QA adapter

`oracle/normative_calendar_wide.wat` (blob `70267bb5730678f81d6138a2224d6b8d9a193eb8`) has 44 exports, zero imports, including `wide_calendar_date` and five result accessors. It is an oracle module, not a member of `src/`, and it does not export `calendar_date`.

`tests/prepare_stage02_option_b_callsite.py` (blob `807ed2ab0e529e5457fe7dad3e88da1e366fb129`) and `tests/run_stage02_b03_callsite_qa.py` (blob `2a0df9cf48a6ab0e7203af141798c298f4fc5648`) create/use a temporary QA callsite adapter. Their test-only exports do not constitute production exports. The B06 and B07 versioned candidates remain under `candidates/option-b/`; no candidate or QA adapter was copied into `src/`.

## Reproducible audit checks

The B08 runner verifies exact source blobs and:
1. `git ls-tree` reports exactly the three `src/*.wat` modules listed above.
2. Each source module has the exact export set above and zero imports.
3. No source export is named `calendar_date` or `wide_calendar_date`.
4. The oracle has `wide_calendar_date` plus all five result accessors, but no `calendar_date` export.
5. The bootstrap contains the neutral context validator/dispatcher and no call to the calendar engine.
6. The Option B callsite adapter remains under `tests/`, and B06/B07 candidates remain under `candidates/option-b/`.

This is a static dependency/entrypoint inventory; it does not execute Native code and does not claim a production date API exists.

## Architecture decision and gate interpretation

The approved Alternative B is retained: keep the repository bootstrap neutral and handle any production integration separately. Therefore B08's inventory gate is PASS, while a production calendar entrypoint is intentionally absent and no production integration is attempted here. The historical Stage01 Production Rebuild ZIP architecture is not restored, and the oracle is not promoted into `src/`.

B06 slots-only candidate Native/full-weave gate: run `47418706021`, job `145341210483`, tested HEAD `ac6d16c010df152cbe19c17099828345f0dc48f6`, PASS; artifact `15883859150` (200,630 bytes), ZIP SHA-256 `e68475ca5ed63cf1d92d5f359e2a7e0b4a4ebeb2f0f0799571bb836c723e02b3` verified against GitHub upload metadata and independently downloaded bytes.  
B07 isolated failure-matrix gate (corrected manifest; supersedes the earlier B07 snapshot): run `47434659539`, job `145396627922`, tested HEAD `8a5c7e17cfcbbbe64cb28b78698fa27d467064d2`, PASS; artifact `15894273316` (7,311 bytes), ZIP SHA-256 `5e60c6883d9b3f285755c140d90c52cbaea146bfc962b37e84a2da73268f48c0` independently verified; ten cases, five distinct failure classes, no fabricated dates.

B06 artifact integrity note: the ZIP passes CRC validation. Its `SHA256SUMS.txt` contains one stale `evidence/summary.json` digest (`62ecc7653ca7607b1d8ae44afad526ca8b83b1eed5423ca6f6a9fb32c394a9dc`); the actual `summary.json` SHA-256 is `55a66aaef8246de9e25396b488791319096049e24e7a465c03cd421ca7b77e1b`. This is the documented `tee`/manifest timing race, not a Native failure; the downloaded ZIP digest, CRC, identity, and Native receipt were verified independently.

B08 production-entrypoint inventory gate: run `47434039117`, job `145394506995`, tested HEAD `4b1d946e01539b3b87bffc5f5f88f2aa40ce2729`, PASS; artifact `15895871681` (4,310 bytes), ZIP SHA-256 `6df51d84b6f70c24864fb5791137f1d85a2aa299bc54f9bb19a72c8cc7f9dec7` independently verified; 3 source modules, 36 exports, 0 imports, no production calendar entrypoint, no production integration; Native not executed and Stage02 not accepted.

B09 historical Stage02 provenance remains open. B10 whole-stage adjudication remains open. Stage02 remains NOT ACCEPTED; Stage03 remains NOT OPENED. No production source, protected branch, main, merge, or release was changed.
