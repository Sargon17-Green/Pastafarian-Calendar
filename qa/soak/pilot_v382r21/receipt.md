# V382R21 API-set namespace and one-hop system dependencies — bounded SYS-host retry

## Accepted predecessor

R20 `fa17bc6d642ce7ba7136d04c0aa8306ec0bebd01`, run `47710459844`, job `146274698074` SUCCESS. Independent archive verification: artifact `16013440092`, 47,295 bytes, SHA-256 `7e35f98fbdab0c40bac0e0727aa4c7797237e4525b280974f40a7d4329f28346`, CRC 8/8. R20 reconstructed the graph from 186 images (Python 59, JDK 127, compiler 0): 1,106 normal descriptors, 15 delay descriptors, 3,860 forwarded exports, 98 unique names, exact graph-reference equality. 43 API-set names; 40 system paths observed, unchanged before/after hashes; 15 absent System32 names had distribution-basename candidates. Build 26100 UBR 33828. No actual mapped-image proof.

Pinned R20 archive SHA-256: `7e35f98fbdab0c40bac0e0727aa4c7797237e4525b280974f40a7d4329f28346`.

## First R21 attempt — NOT_ACCEPTED

Commit `de4210b94e47482c146374b73671716989b21a1a`, run `47711584625`, job `146278274308` FAILURE. Artifact `16013616891`, 984 bytes, SHA-256 `e1e9aa5ea860597bbb1f1f55860b89f4117bf95b93e326264ef962c6566fe67f`. The result receipt reports `ValueError('non-DLL host winaccel.sys')`; self-test was positive 1 / negative 5. The parser stopped while validating the on-disk API-set namespace, before saving `namespace.json` or scanning any system PE files. Contract mappings, missing files, parse errors and system-image outputs were empty. No target execution and no Native date calls.

Adjudication: the parser imposed a DLL-only extension rule on API-set value hosts. The observed namespace contains a `.sys` host candidate. This is a parser-scope defect, not evidence that the PE parser or the target application failed. The host must be retained and classified rather than silently discarded or treated as a DLL.

## Bounded retry

Branch: `qa/issue29-27-v382r21-api-set-system-dependencies`, based exactly on accepted R20 commit above. Four-file retry is guarded against that parent and the pinned R20 PE parser.

- Accept and classify `.dll` as `user-mode-dll` and `.sys` as `sys-driver-candidate`; keep rejecting unrecognized host extensions.
- Extend the parser self-test with a positive `.sys` host and a negative `.exe` host.
- For a `.sys` candidate, check only the exact `System32\\drivers\\name` and `System32\\name` paths. No recursive search.
- Reuse the pinned R20 PE parser to statically inspect any present driver candidate; record missing candidates explicitly.
- Observe Authenticode status and signer/timestamp certificate metadata for exact hashed files, including files in the two permitted directories. This remains a current signature observation, not a historical revocation verdict.
- Retain all 43 contract mappings, aliases, flags, exact hashes and one-hop import/forwarder relationships. Do not claim API loader resolution.

## Retry guard correction

The first SYS-host retry workflow attempt, run `47896544454`, stopped at the Git ancestry guard. The branch retained the original R21 preparation commit `de4210b94e47482c146374b73671716989b21a1a` in addition to the four retry commits, so `HEAD~4` was not the R20 base. The job stopped before Python; no namespace parse or PE scan ran. The guard now verifies that the exact R20 commit is the merge-base ancestor and compares the exact four changed paths from that base, rather than assuming a fixed number of commits.

## Second parser attempt — NOT_ACCEPTED

Run `47896723535`, job `146901179438`, FAILURE in the namespace parse step after the ancestry guard passed. Artifact `16092789401`, 998 bytes, SHA-256 `216fc7e64f1b1153ea96b0073c8b12cee740f424bfaac05da2598a500a18878d`. The prior `.sys` value was accepted; the next actual namespace value exposed another legitimate host suffix, `winspool.drv`, and the strict allowlist stopped with `unsupported API-set host extension winspool.drv`. No namespace snapshot, contract mappings or PE scan was produced; signature observation was skipped. This is the same narrow parser-validation issue, not a PE parser failure.

The next bounded retry explicitly classifies `.drv` as `user-mode-driver`, alongside `.dll` and `.sys`. The self-test now contains positive examples for all three suffixes and continues to reject `.exe`. `.drv` is checked in System32; `.sys` is checked in System32\\drivers then System32. No recursive search or arbitrary extension acceptance.

## R21 bounded retry — SUCCESS, static evidence only

Commit `03c99ba678991431543f6cb89687c73fab2ba4a3`, run `47897031732`, job `146902288209` SUCCESS. Artifact `16094536537`, ZIP SHA-256 `3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820`. `result.json` SHA-256 `2c4459fb04687ad5ddfcf08d6b58df819de1098b88c69ea14832c97f337e80f6`; `namespace.json` SHA-256 `5b0d0e9180d0cd7b8a7550ce61b82d33423b8853e8c18e6937fa81e82980171b`; `signatures.json` SHA-256 `efa7039c5732de30a18ff39ec16250dfd8c334d1928f039aea037ca10b7cad89`.

- Windows build 26100 / UBR 33828; on-disk `apisetschema.dll` SHA-256 `e4e111f07f5f2fb357ef9dba5acc17872a58161876b24c3548aa30de3082c8fd`, `.apiset` schema v6, 981 entries.
- The full namespace contained 791 DLL-host values, 46 SYS-host values, 3 DRV-host values and 147 empty host values; 283 distinct nonempty host names, including 15 distinct `.sys` and one distinct `.drv` host. These are full-namespace counts, not the targeted 43-contract host count.
- For the 43 contracts extracted from the R20 system-image graph, 20 had exact namespace entries and 23 did not. No exact alias value was found for those 23. The 23 unresolved contracts are:
  `api-ms-win-core-datetime-l1-1-0.dll`, `api-ms-win-core-debug-l1-1-0.dll`, `api-ms-win-core-errorhandling-l1-1-0.dll`, `api-ms-win-core-fibers-l1-1-0.dll`, `api-ms-win-core-fibers-l1-1-1.dll`, `api-ms-win-core-file-l1-1-0.dll`, `api-ms-win-core-file-l1-2-0.dll`, `api-ms-win-core-file-l2-1-0.dll`, `api-ms-win-core-interlocked-l1-1-0.dll`, `api-ms-win-core-kernel32-legacy-l1-1-1.dll`, `api-ms-win-core-libraryloader-l1-1-0.dll`, `api-ms-win-core-localization-l1-2-0.dll`, `api-ms-win-core-memory-l1-1-0.dll`, `api-ms-win-core-processenvironment-l1-1-0.dll`, `api-ms-win-core-processthreads-l1-1-0.dll`, `api-ms-win-core-processthreads-l1-1-1.dll`, `api-ms-win-core-rtlsupport-l1-1-0.dll`, `api-ms-win-core-synch-l1-1-0.dll`, `api-ms-win-core-synch-l1-2-0.dll`, `api-ms-win-core-sysinfo-l1-1-0.dll`, `api-ms-win-core-sysinfo-l1-2-0.dll`, `api-ms-win-core-timezone-l1-1-0.dll`, `api-ms-win-core-util-l1-1-0.dll`.
- Two host candidates for those 43 contracts were found: `kernelbase.dll` and `ucrtbase.dll`. 41 PE images were parsed (40 prior system images plus one additional host); all 40 prior hashes matched, zero differed, zero candidates were missing, and zero PE parse errors occurred.
- One-hop graph: 522 names and 1,866 references. No recursive expansion.
- Signature observations: 42 files, all status `Valid`; 39 Catalog and 3 Authenticode signatures; signer and timestamp certificate metadata present for all 42; pre/post SHA-256 unchanged for all 42. This is current Windows signature status only. `historicalRevocationVerified=false` remains.

The 23 exact misses are a material unresolved result, not a parser failure and not evidence of loader fallback. The next bounded step is R22: read the active x64 PEB `ApiSetMap` pointer without modifying memory, parse its v6 namespace, and compare the same 43 exact contract names against both the R21 on-disk namespace and the active PEB namespace. The x64 field offset is derived from the PEB prefix in the pinned [phnt ntpebteb.h source](https://github.com/winsiderss/phnt/blob/53fbbdc5b5d2b08761db1c7b26bfa8c820924356/ntpebteb.h): `PEB.ApiSetMap` at `0x68`; the capture will assert the offset with `Marshal.OffsetOf` before reading. If the 23 remain absent, inspect exact physical contract-file presence and source import/forwarder types; do not invent a version fallback.

## Gates that remain closed

The on-disk `apisetschema.dll` namespace is not the active PEB namespace. This retry does not call the API-set loader, resolve KnownDLL/SxS search order, prove architecture-specific runtime selection, or map/execute target images. Current Authenticode observations do not prove historical revocation status or trust admission.

R21 remains OPEN / NOT_ACCEPTED until the retry artifact is reviewed. Issue29 remains OPEN; `historical_revocation_verified=false`, `trust_admitted=false`, `system_images_qualified=false`, `admitted_engines=0`, and Native / whole-year / independent credit remain zero. `STOP_NEW_NATIVE_SOAK_DISPATCH=true`.


## R21 completed static evidence — independently adjudicated 2026-12-07

Run [47897031732](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47897031732) completed/success at `03c99ba678991431543f6cb89687c73fab2ba4a3`. Artifact 16094536537, 55,093 bytes, independent SHA-256 `3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820`, ZIP CRC 10/10. No target execution. Windows build 26100 UBR 33828. Namespace V6, 981 entries, all 981 HashedLength values correspond to the UTF-16 byte length before the final hyphen.

Independent offline reanalysis of the actual JSON archive:
- Reconstructed one-hop reference sets from 41 PE records (normal, delay, forwarded exports): exact equality with all 522 graph names and 1,866 distinct (name, source, relation) edges. All 41 PE images x64/PE32+. Forty prior system-image hashes identical, zero different, one new. No missing scanned system files and no parse errors.
- All 42 signature query paths and digests match the signature observations and schema/PE records; all 42 status Valid and before/after SHA-256 unchanged. 39 Catalog, 3 Authenticode. These are current OS trust observations only.
- 43 original API-set contract names: 20 exact and 23 nonexact. For every one of the 43, there is exactly one entry matching the namespace hashed prefix; captured final version component is at least the requested one. Preserve the original NO_EXACT_ENTRY observations; the 23 are now STATIC_PREFIX_CANDIDATE, not proven live loader mappings. Three original contracts have importer-specific alias values (two processthreads versions and util); retain both default and kernel32.dll-specific hosts.
- Expanded 522-name one-hop graph contains 393 API-set names (195 exact, 198 nonexact) and 129 physical names. 392/393 API-set names have one hashed-prefix candidate, none with a lower final version than requested; one lacks a unique candidate: ext-ms-win-gdi-desktop-l1-1-0. Thirteen contract names have multiple value entries. There are 60 distinct candidate host strings including an empty host. 29/129 physical one-hop names appear in the scanned PE inventory. No recursive closure claim.
- Member SHA-256: result.json 2c4459fb04687ad5ddfcf08d6b58df819de1098b88c69ea14832c97f337e80f6; namespace.json 5b0d0e9180d0cd7b8a7550ce61b82d33423b8853e8c18e6937fa81e82980171b; contract-mappings.json c760cadf47b643beffd802d5a8fd11924c5fb79dfd3d991ec6950928799a577b; one-hop-graph.json 60d13500271db31e3924d978046caeacc2199a10f9e320c9099e7364cdb2b761; signatures.json efa7039c5732de30a18ff39ec16250dfd8c334d1928f039aea037ca10b7cad89.

Reference distinction: https://www.geoffchappell.com/studies/windows/win32/apisetschema/index.htm describes V6 hashed-prefix lookup; https://learn.microsoft.com/en-us/windows/win32/api/apiquery2/nf-apiquery2-getapisetmodulebasename documents a supported running-system schema query, subject to API availability. Neither is direct evidence of the running schema on this pinned runner.

Disposition: STATIC_NAMESPACE_AND_ONE_HOP_CAPTURED_NOT_ADMITTED. Static evidence capture accepted; system-image qualification and actual loader mapping remain NOT_ACCEPTED. NEXT: check availability of documented GetApiSetModuleBaseName on the exact build, then bounded observer-only query of the 43 original contracts if available; preserve alias limitations, compare to static candidates, no target loads or executions. If unavailable, report blocked for supported live query and evaluate a separate read-only active namespace observer. No historical revocation claim. Issue29 OPEN, all admission/credit flags unchanged, STOP_NEW_NATIVE_SOAK_DISPATCH=true. Documentation-only commit; R21 execution guard deliberately not invoked.
