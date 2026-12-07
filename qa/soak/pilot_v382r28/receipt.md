# V382R28 — static PE census of vmsvc.dll

## Purpose

R27 found vmsvc.dll at the exact path %SystemRoot%/System32/drivers/vmsvc.dll. R28 statically parses that exact file with the pinned R20 PE parser, after rechecking its size and SHA-256 on the R28 runner. This captures the direct imports, delay imports and export forwarders of the DLL that vmsvcext.sys imports.

## Frozen inputs

- R27 run: 47917317896
- R27 artifact: 16103627706
- R27 artifact SHA-256: dd6629ef386432a8a5fd83e47b4712e4e7f50eff2717ab6ae0f917a87038cb7f
- R27 vmsvc.dll SHA-256: d41a939ed0331fbcabcdfe0d87020a5e71ee1eefc50cb5f23baf60f3b60d5416
- R21 artifact: 16094536537, SHA-256 3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820
- R25 artifact: 16102462475, SHA-256 6b5db0c54256987d92bb1c4416879ddab77c74568c84b06682381a1c2752824b
- Pinned R20 parser Git blob SHA-1: 42fd3215ff40f55aa7efce028cecf8625855bd56

## Scope and safety

- Exact path only: System32/drivers/vmsvc.dll.
- Re-hash and require byte equality with R27 before parsing.
- Static PE metadata only: machine, PE32+, DLL characteristic, normal imports, delay imports and export forwarders.
- Compare one-hop dependency names with R21's 41-image inventory and R25's existing one-hop graph.
- No image mapping, no LoadLibrary, no execution, no recursive closure.

Initial status: PREPARED_PENDING_RUN. Issue29 remains OPEN; all admission/credit flags remain false/zero; STOP_NEW_NATIVE_SOAK_DISPATCH=true.


## R28 completed — static PE census of vmsvc.dll

Run 47918041577 completed SUCCESS; artifact 16105195221, ZIP SHA-256 c7b23ba2d8185ea16eecf9f24e271e3419bb00a365d06784f1cacdda97c24a3f. Pinned R20 parser Git blob SHA-1 matched exactly 42fd3215ff40f55aa7efce028cecf8625855bd56. R21, R25 and R27 input artifacts passed their ZIP SHA-256 pins.

The exact System32\drivers\vmsvc.dll bytes were unchanged from R27 and parsed as x64 PE32+ DLL (machine 0x8664), 107,584 bytes. Authenticode status inherited from R27 is Valid. The static PE census found:
- 2 normal imports: cng.sys and securekernel.exe
- 0 delay imports
- 0 export forwarders
- securekernel.exe already appears in R25's one-hop graph
- cng.sys is a new physical dependency name, absent from both R21's 41-image inventory and R25's graph

No image was mapped or executed. NEXT: check only System32\drivers\cng.sys and System32\cng.sys for existence, SHA-256 and current Authenticode status. No recursive search or load.
