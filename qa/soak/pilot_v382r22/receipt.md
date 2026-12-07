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

## R22 capture — SUCCESS, namespace comparison only

Commit `89be83b8ccbaeddd0aafebe80478db94f72e3870`, run `47899326843`, job `146910299184` SUCCESS. Artifact `16093389665`, 33,213 bytes, SHA-256 `7fb2632ac49b38b63a3cf10fba90cab7d684c0dd7e9c4eabe6303246d2e9c9e0`. Raw active namespace `active-peb-namespace.bin`: 127,672 bytes, SHA-256 `5ba5041e11691e4228294e4c9c438ab5c8c4a6cb0b8b534bc0e9bd24e1acfbf7`.

- Active x64 PEB namespace: v6, 982 entries, HashFactor 31, captured from the current `pwsh` process at asserted `PEB.ApiSetMap` offset `0x68`.
- On-disk schema: v6, 981 entries, size 127,008, HashFactor 31. Full `apisetschema.dll` SHA-256 remained the R21 pin.
- The active namespace had one additional entry, `schemaext-win3-product-extension-clientcore`; no on-disk-only entries. Eight shared entries had different host values: six `ext-ms-win-hyperv-*` names and two `ext-ms-win-ntos-*` names.
- For the 43 R21 contract names, exact full-name lookup still yielded 20 in each namespace and 23 missing in both. The 43 exact physical `System32\\<contract>.dll` files were all absent; this search was deliberately limited to those exact paths.
- Preliminary static prefix check against active PEB raw bytes found a single `HashNameLength`-matching entry for each of the 43 requests, with no hash collision among those requests. All 43 selected entry values matched the R21 on-disk namespace values. This is a candidate result; R23 will verify the actual sorted hash-table lookup against both raw namespaces before treating it as established.

## R23 next — replay the v6 hash-table lookup

The pinned [WinObjEx64 ntdll-derived implementation](https://github.com/hfiref0x/WinObjEx64/blob/da737fe22736917446869138deb2809d85834d91/Source/Shared/ntos/ntldr.c) shows the v6 lookup path: trim the final minor-version component from the requested contract, calculate the hash using `HashFactor`, binary-search the sorted hash table, then compare the request prefix using the namespace entry's `HashNameLength`. R23 will independently replay that exact static lookup against both the active PEB bytes and the on-disk section, validate hash-table indices and collisions, and apply parent-name alias overrides to the 41 System32 image references. No loader function will be called.

This is reverse-engineered algorithm replay, not proof that the Windows loader executed the same resolution for a particular load event. R23 remains OPEN / NOT_ACCEPTED until the raw-table replay and alias selection are independently reviewed. Historical revocation, trust admission, system-image qualification and Native/Soak credit remain closed.

## R23 preliminary raw-table analysis (pre-run; not acceptance)

An offline inspection of the pinned R22 active PEB bytes found that the 43 requested contract names produce 43 unique hash values, each with one matching sorted hash-table entry; the selected entry's `HashNameLength` equals the stripped request-prefix length in every case. Those requests select 41 unique namespace entries (two pairs of minor-version requests share entries). The 23 names reported as missing by full-name lookup are therefore candidates for the v6 minor-suffix lookup path, not established unresolved imports. A preliminary comparison also found identical selected value arrays for all 43 requests between the active PEB bytes and the R21 parsed on-disk namespace. R23 must repeat these checks from raw disk and PEB namespace bytes, including the on-disk hash table, before this observation can be accepted.

## Safety and admission boundaries

This is read-only process-memory inspection and static parsing. It does not execute target binaries, call the API-set loader, map target images, call Native calendar code, or produce Native / whole-year / independent-engine credit. It cannot establish actual loader resolution or system-image qualification.

R22 is OPEN / NOT_ACCEPTED until its artifact and logs are reviewed. Issue29 remains OPEN. Historical certificate revocation, trust admission, active loader resolution and production qualification remain unproven. `STOP_NEW_NATIVE_SOAK_DISPATCH=true`.
