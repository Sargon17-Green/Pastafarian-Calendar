# V382R26 — exact-path observation of new one-hop physical dependencies

## Purpose

R25's pinned static PE census found 20 unique one-hop edges whose module names were not present in the R21 41-image inventory, representing 12 distinct non-API-set modules. R26 observes those 12 names at their exact System32 path, recording file existence, SHA-256 and current Authenticode status.

## Frozen input

- R25 run: 47916243936
- R25 artifact: 16102462475
- R25 artifact SHA-256: 6b5db0c54256987d92bb1c4416879ddab77c74568c84b06682381a1c2752824b
- R25 one-hop graph schema: V382R25_ONE_HOP_STATIC_PE_DEPENDENCIES/1

## Exact scope

The 12 expected modules are:
combase.dll, container.dll, mpr.dll, ntoskrnl.exe, securekernel.exe, vid.dll, virtdisk.dll, vmsvc.dll, vmwpctrl.dll, wc_storage.dll, wer.dll, xmllite.dll.

For each, inspect only the exact path %SystemRoot%/System32/<name>. No recursive search, no alternate directories, no loading. If missing, record missing. For existing files, record SHA-256 before/after, size, version and current Authenticode signer/timestamp certificate metadata.

## Safety and interpretation

- No PE image mapping, LoadLibrary or execution.
- Authenticode is a current observation, not historical revocation proof.
- File presence does not prove loader search-order selection or importer-specific resolution.
- This is still one-hop dependency evidence; do not recursively expand the graph here.
- No Native date calls, no Soak, no production admission.

Initial state: PREPARED_PENDING_RUN. Issue29 remains OPEN; all admission/credit fields remain false/zero; STOP_NEW_NATIVE_SOAK_DISPATCH=true.
