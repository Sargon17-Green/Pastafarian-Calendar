# V382R23 — read-only current-process PEB ApiSetMap observer

## Why this branch exists

R22 exhausted the documented GetApiSetModuleBaseName path on the pinned Windows Server 2025 runner. The API-query contract and export are present, IsApiSetImplemented returns TRUE for all 43 source contracts, but GetApiSetModuleBaseName returns E_NOTIMPL (0x80004001) for all 43 contracts, both suffix-free and .dll forms, even when loaded with Microsoft's documented LOAD_LIBRARY_SEARCH_SYSTEM32 policy. See the R22 receipt update and artifact 16099638037.

This branch evaluates a separate, read-only observer of the current process's PEB ApiSetMap. It does not treat the private layout as a supported production API.

## Frozen inputs

- R21 static capture run: 47897031732
- R21 artifact: 16094536537
- R21 artifact SHA-256: 3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820
- R21 namespace: V6, 981 entries, Windows Server 2025 x64 build 26100 UBR 33828
- R22 final run: 47909970100, artifact 16099638037, 43/43 E_NOTIMPL

## Read-only observer design

- Use NtQueryInformationProcess(ProcessBasicInformation) to obtain the current process PEB address.
- On the pinned x64 build only, read the ApiSetMap pointer at PEB offset 0x68 through ReadProcessMemory against the current process.
- Read the V6 API_SET_NAMESPACE header and exact Size bytes; validate bounds, entry/hash tables, strings, indices and counts before interpreting them.
- Parse all namespace entries and value aliases/hosts.
- Compare the active PEB bytes against the on-disk apisetschema.dll .apiset section, and compare parsed entries against R21 namespace.json.
- For the 43 original contracts, report exact entries and hash-verified or prefix-only candidates using each entry's HashedLength and the active namespace hash table. Preserve all candidate values; do not silently collapse aliases.
- No target DLL, compiler, converter, runtime engine or project executable is loaded. No target execution, Native date calls or Soak calls.

## Important limitations

PEB.ApiSetMap offset 0x68 and the V6 structures are private implementation details, not a stable public ABI. Microsoft documents the PEB structure but hides internal fields in reserved storage and warns that internal layouts can change. This observer is therefore build-pinned to Windows Server 2025 x64 build 26100 UBR 33828, read-only, and evidence-only.

A PEB namespace capture is stronger than reading the file alone because it observes the schema pointer in the current process. It still does not directly execute or instrument the loader's resolution routine, prove importer-specific selection in every process, verify host files/exports, or qualify system images.

## Gates

The workflow must stop if the process is not x64, the OS build/UBR differs from the frozen R21 image, NtQueryInformationProcess fails, the PEB pointer is invalid, the map is not V6, or any bounds/integrity checks fail.

Initial status: PREPARED_PENDING_RUN. No V382R23 PEB observation has run yet. Issue29 remains OPEN; historicalRevocationVerified=false, trustAdmitted=false, systemImagesQualified=false, admittedEngines=0, all date/whole-year/independence credit remains zero, and STOP_NEW_NATIVE_SOAK_DISPATCH=true.


## R23 attempt 1 — valid active PEB header, static-count gate too strict

Run 47911534241, commit 950c4be939cad6177c6cc5fb1cee9ccd6facb4a5, artifact 16101026443, ZIP SHA-256 522f1445f9401e6160409b26eb4f3a3d3b76d84796fb2e20d0f431525ed16fec. Exact R22 parent guard passed; the R21 artifact SHA-256 was verified. The observer successfully queried ProcessBasicInformation, read PEB.ApiSetMap at x64 offset 0x68 using ReadProcessMemory, and validated a V6 header, aligned non-null pointer, sorted hash table and full 982-index coverage.

The active map reports 982 entries and 127,672 bytes, whereas R21's on-disk capture reports 981 entries and 127,008 bytes. The first implementation incorrectly treated this difference as a fatal mismatch and stopped before comparing the active map with the on-disk .apiset section or reporting contract candidates. No target modules were loaded or executed. This is an evidence-comparison guard defect, not evidence of corrupt PEB data.

The bounded retry now preserves both schemas and computes entry-set differences, shared-entry differences, byte equality against the on-disk section, and active 43-contract exact/hash-prefix candidates. It will not require static and active counts to be identical.
