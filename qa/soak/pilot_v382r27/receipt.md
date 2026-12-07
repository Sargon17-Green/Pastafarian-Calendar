# V382R27 — bounded resolution probe for the missing vmsvc.dll import

## Purpose

R25 static PE metadata records vmsvcext.sys importing vmsvc.dll. R26 found 11/12 non-API-set one-hop dependency names at exact System32 paths; vmsvc.dll was missing at System32/vmsvc.dll. R27 checks only a short, explicit set of candidate paths and read-only Windows component metadata to determine whether the file is elsewhere or the relevant Hyper-V component is not installed.

## Frozen input

- R26 run: 47916711617
- R26 artifact: 16103830676
- R26 artifact SHA-256: 06b524684ce7fb8e82882aa3c40b025b05b7068497c315d7866045fed82ad667

## Bounded checks

Exact candidate paths:
- System32/vmsvc.dll
- System32/drivers/vmsvc.dll
- System32/vmms/vmsvc.dll
- System32/HostComputeService/vmsvc.dll
- System32/vmcompute/vmsvc.dll

Also inspect only top-level WinSxS manifest names and component-directory names containing vmsvc (no recursive search), Hyper-V feature state through Get-WindowsFeature if available, and service registration for vmsvcext, vmms and vmcompute.

For any exact file found, record size, SHA-256 before/after, version and current Authenticode status. No file loading.

## Interpretation

This is an investigation of one unresolved physical import name. A missing file at the default System32 path is not proof of a broken installation or loader failure. Feature installation state and exact alternate locations must be observed before drawing a conclusion. No recursive search, no guessed path promotion, no target module load, no execution, no historical revocation or trust admission.

Initial status: PREPARED_PENDING_RUN. Issue29 remains OPEN; all admission/credit fields remain false/zero; STOP_NEW_NATIVE_SOAK_DISPATCH=true.


## R27 completed — vmsvc.dll found in System32\drivers

Run 47917317896 completed SUCCESS; artifact 16103627706, ZIP SHA-256 dd6629ef386432a8a5fd83e47b4712e4e7f50eff2717ab6ae0f917a87038cb7f. Windows Server 2025 build 26100 UBR 33828 AMD64.

The five exact candidate paths produced one hit:
- System32\vmsvc.dll — MISSING
- System32\drivers\vmsvc.dll — PRESENT
- System32\vmms\vmsvc.dll — MISSING
- System32\HostComputeService\vmsvc.dll — MISSING
- System32\vmcompute\vmsvc.dll — MISSING

The found file is 107,584 bytes, version 10.0.26100.33648, SHA-256 d41a939ed0331fbcabcdfe0d87020a5e71ee1eefc50cb5f23baf60f3b60d5416. Authenticode Status Valid; hash stable before/after. No target file was loaded.

Hyper-V feature query returned Installed. vmms and vmcompute service registrations exist and both services are Running. vmsvcext service registration was absent. No top-level WinSxS manifest or component-directory name containing vmsvc was found; this bounded name check does not prove component-store absence.

Adjudication: the R26 System32-only missing result was a path-scope gap. The direct import name vmsvc.dll is present at System32\drivers\vmsvc.dll and currently signed. This resolves the file-presence question for the current runner, but does not prove the kernel/loader's exact import resolution path or that vmsvcext.sys is loaded.

NEXT: static-parse the exact vmsvc.dll bytes using the same pinned R20 parser, verify PE architecture and capture its own normal/delay imports and forwarders. No loading, no recursive closure.
