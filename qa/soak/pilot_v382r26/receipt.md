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


## R26 completed — 12 one-hop physical dependency names observed

Run 47916711617 completed SUCCESS; artifact 16103830676, ZIP SHA-256 06b524684ce7fb8e82882aa3c40b025b05b7068497c315d7866045fed82ad667. Windows Server 2025 build 26100 UBR 33828 AMD64.

Of the 12 non-API-set one-hop module names not in R21's 41-image inventory:
- 11 were present at their exact System32 path.
- All 11 present files returned Authenticode Status Valid.
- All 11 hashes were stable before/after signature observation.
- Zero observation errors.
- One name, vmsvc.dll, was missing at System32\vmsvc.dll.

The 11 present files are combase.dll, container.dll, mpr.dll, ntoskrnl.exe, securekernel.exe, vid.dll, virtdisk.dll, vmwpctrl.dll, wc_storage.dll, wer.dll and xmllite.dll. The missing vmsvc.dll is a normal import of vmsvcext.sys in the R25 static PE census.

This does not prove a loader failure: the exact System32 path is absent, but optional-component state and any bounded alternate component path have not yet been checked. The active PEB schema host vmsvcext.sys remains only a namespace mapping; the driver itself was not loaded.

NEXT: bounded read-only diagnosis of vmsvc.dll only: exact candidate paths (System32\drivers, System32\vmms, System32\HostComputeService, System32\vmcompute), top-level WinSxS manifest/component names, Hyper-V feature/service registration. No recursive search and no module load. If no candidate exists, record unresolved/feature-dependent; do not invent a path or claim runtime resolution.
