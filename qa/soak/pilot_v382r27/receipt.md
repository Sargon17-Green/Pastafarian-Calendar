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
