# V382R22 — active PEB API-set namespace snapshot

## Purpose

R21 successfully captured the on-disk API-set v6 namespace from `System32\\apisetschema.dll`, but 23 of the 43 exact contract names extracted from the R20 system-image graph had no exact entry in that on-disk namespace. R22 asks a narrower question: does the active API-set namespace pointer in the current x64 process PEB contain those contracts, or is it identical to the on-disk schema?

## Frozen inputs

- R21 success run: `47897031732`, commit `03c99ba678991431543f6cb89687c73fab2ba4a3`.
- R21 artifact: `16094536537`, 55,093 bytes, SHA-256 `3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820`.
- R21 on-disk `apisetschema.dll` SHA-256: `e4e111f07f5f2fb357ef9dba5acc17872a58161876b24c3548aa30de3082c8fd`.
- Required runner build: Windows 10.0.26100, UBR 33828.
- Pinned R21 schema parser blob: `16aa5a7ed72fc84107e2f297b23138945bad3b62`.
- Pinned R20 static PE parser blob: `42fd3215ff40f55aa7efce028cecf8625855bd56`.

## Capture method

- Require native x64 PowerShell and x64 Windows.
- Obtain the current process PEB address using `NtQueryInformationProcess(ProcessBasicInformation)`.
- Derive the x64 `PEB.ApiSetMap` field offset from the PEB prefix structure and assert it equals `0x68` using `Marshal.OffsetOf`.
- The field layout is pinned to [PHNT ntpebteb.h at commit 53fbbdc5b5d2b08761db1c7b26bfa8c820924356](https://github.com/winsiderss/phnt/blob/53fbbdc5b5d2b08761db1c7b26bfa8c820924356/ntpebteb.h). This is an internal Windows structure layout, not a documented stable Win32 API contract.
- Read only the pointer, 28-byte API-set header, and the exact schema `Size` bytes with `ReadProcessMemory` against the current process handle. No memory writes, no remote process reads, no loader calls.
- Require schema version 6, bounded size/count/offsets, and stable header bytes across the two reads.
- Parse the active PEB bytes with the pinned R21 schema parser. Compare them with the pinned R21 on-disk namespace and all 43 exact contract names.
- Check only exact `System32\\<contract>.dll` file paths for physical contract-file presence. No recursive search, WinSxS, KnownDLL or loader fallback inference.

## Expected evidence

The artifact will contain the raw active PEB namespace bytes, capture metadata, parsed namespace comparison, per-contract exact status (active-only / on-disk-only / both / missing in both), full namespace entry differences, and exact System32 contract-file presence checks.

## Safety and admission boundaries

This is read-only process-memory inspection and static parsing. It does not execute target binaries, call the API-set loader, map target images, call Native calendar code, or produce Native / whole-year / independent-engine credit. It cannot establish actual loader resolution or system-image qualification.

R22 is OPEN / NOT_ACCEPTED until its artifact and logs are reviewed. Issue29 remains OPEN. Historical certificate revocation, trust admission, active loader resolution and production qualification remain unproven. `STOP_NEW_NATIVE_SOAK_DISPATCH=true`.
