# V382R30 — static PE census of cng.sys

## Purpose

R29 found cng.sys at the exact System32/drivers path and recorded a current Valid Authenticode status. R30 parses those exact bytes using the pinned R20 static PE parser, after rechecking size and SHA-256 on the R30 runner. Capture normal imports, delay imports and export forwarders.

## Frozen inputs

- R29 run: 47918452294
- R29 artifact: 16105195711
- R29 artifact SHA-256: f92eaad4f5bf3fb9f05f43e4e0e26c2617b18f33ef19b59a3fee8f04dfd23d0e
- cng.sys SHA-256: 0d2ce674fef68d695945e3836cec22264160d6f92977417a6f437c4f6a56ae7f
- R21 artifact: 16094536537, SHA-256 3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820
- R25 artifact: 16102462475, SHA-256 6b5db0c54256987d92bb1c4416879ddab77c74568c84b06682381a1c2752824b
- Pinned R20 parser Git blob SHA-1: 42fd3215ff40f55aa7efce028cecf8625855bd56

## Scope and safety

- Exact path only: System32/drivers/cng.sys.
- Re-hash and require byte equality with R29 before parsing.
- Static PE metadata only: machine, PE32+, DLL characteristic, normal imports, delay imports and export forwarders.
- Compare one-hop dependency names with R21's 41-image inventory and R25's existing graph.
- No image mapping, no LoadLibrary, no execution, no recursive closure.

Initial status: PREPARED_PENDING_RUN. Issue29 remains OPEN; all admission/credit flags remain false/zero; STOP_NEW_NATIVE_SOAK_DISPATCH=true.


## R30 attempt 1 — R29 artifact SHA-256 pin transcription error

Run 47918897529 passed the exact-parent guard, pinned-parser Git blob check, and R21/R25 artifact downloads. The R29 ZIP was downloaded, but its SHA-256 was f92eaad4f5bf3fb9f05f43e4e0e26c2617b18f33ef19b59a3fee8f04dfd23d0e; the R30 constant contained an incorrectly transcribed digest. The workflow stopped before Python parsing. No cng.sys bytes were parsed.

The retry corrects the R29 ZIP digest in the workflow, script and receipt. No parser or input scope changes.


## R30 attempt 1 — IMAGE_FILE_DLL assumption for .sys

Run 47919122504 passed the parent/parser guards and verified all three input ZIPs. The pinned parser parsed the file but the script rejected it because it assumed a .sys image must have IMAGE_FILE_DLL=false. That assumption is not a safe invariant for PE driver images. No image was loaded or executed; the parser's header fields were available, but the first artifact did not preserve them separately.

The retry records machine, PE32+ and IMAGE_FILE_DLL independently, and requires only x64 PE32+ for this pinned Windows runner. It does not infer driver/user-mode classification from the DLL characteristic bit.


## R30 completed — static PE census of cng.sys

Run 47919403294 completed SUCCESS; artifact 16104573090, ZIP SHA-256 7b6fc9f1a0c24af90e7e7c7dd55b20eae6174c3976e356c5c2462d6b10ddfb79. R21, R25 and R29 ZIP digests were verified; the exact pinned R20 parser Git blob SHA-1 matched.

The exact cng.sys bytes remained SHA-256 0d2ce674fef68d695945e3836cec22264160d6f92977417a6f437c4f6a56ae7f and parsed as machine 0x8664, PE32+, 974,448 bytes. IMAGE_FILE_DLL characteristic is TRUE despite the .sys extension; therefore this bit is recorded but not used as a driver-vs-DLL classifier.

- 3 normal imports: ntoskrnl.exe, hal.dll, symcryptk.dll
- 0 delay imports
- 0 export forwarders
- ntoskrnl.exe already appears in R25's graph
- hal.dll and symcryptk.dll are new physical dependency names not present in R21/R25 inventories

No PE image mapping or execution. NEXT: inspect exact candidate paths in System32 and System32\drivers for hal.dll and symcryptk.dll; record file presence, hashes and current Authenticode status. No recursive search or loading.
