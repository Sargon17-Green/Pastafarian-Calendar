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


## R23 attempt 2 — complete PEB capture; result JSON valid, final log key typo

Run 47911891163, commit 52ae7c60e2491230d693e4be95b266a40be8fd15, artifact 16100977055, ZIP SHA-256 dd1a3bb507d428b1eff3c596607668ab891ba63f94807a10ab1b24724699c109.

The PEB read and complete parser succeeded. The artifact contains active-namespace.json and peb-apiset.json. The job returned failure only because a final console-summary line referenced a removed JSON key after the comparison model was expanded; this did not affect the already-written evidence.

Confirmed active PEB:
- V6, 982 entries, size 127,672 bytes, hash factor 31; sorted hash table and 982/982 index coverage.
- PEB pointer obtained with NtQueryInformationProcess and read via ReadProcessMemory at x64 PEB offset 0x68.
- The active bytes do not equal the on-disk .apiset section (127,008 bytes, 981 entries).
- Relative to the R21 static namespace: one active-only entry, no static-only entries, and eight changed shared entries. The added entry is schemaext-win3-product-extension-clientcore (flags 4, no values).
- The eight changed entries are:
  ext-ms-win-hyperv-compute-l1-2-5 (empty -> computecore.dll);
  ext-ms-win-hyperv-compute-legacy-l1-1-0 (empty -> vmcompute.dll);
  ext-ms-win-hyperv-computenetwork-l1-1-1 (empty -> computenetwork.dll);
  ext-ms-win-hyperv-computestorage-l1-1-2 (empty -> computestorage.dll);
  ext-ms-win-hyperv-devicevirtualization-l1-1-1 and -l1-2-2 (empty -> vmdevicehost.dll);
  ext-ms-win-ntos-trace-l1-1-0 (dtrace.sys -> empty);
  ext-ms-win-ntos-vmsvc-l1-1-0 (empty -> vmsvcext.sys).
- All 43 source contracts have an active namespace match: 20 exact entries and 23 unique hash-verified prefix matches; zero ambiguous and zero missing.
- All 20 exact default-host comparisons match R21.
- Independent offline comparison of all 23 nonexact contracts found the same single prefix candidate names and the same alias/host/flags values as R21 static namespace. The retry adds this 23/23 comparison to the machine-generated JSON.

No target modules were loaded or executed. No Native date calls or Soak calls. Status remains evidence-only / NOT_ADMITTED.

## R23 attempt 3

The next commit only corrects the final console-summary key and records the 23/23 static-prefix comparison in the JSON, then repeats the same bounded observer once. It does not change the PEB read, parser, hash algorithm, or contract scope.


## R23 attempt 3 — successful complete active PEB capture

Run 47912416639, commit 45efaa38b800eb7590c087587b269baad29833c8, artifact 16101817249. Artifact ZIP SHA-256 be5c19b8e75cb3d2957707ed7f9cc7357143fd22c4d415bf5a4800180435d1e2. Workflow/job completed SUCCESS; artifact contains active-namespace.json and peb-apiset.json.

Final measured result:
- Windows Server 2025 Datacenter, build 26100 UBR 33828, x64.
- PEB.ApiSetMap at offset 0x68 read successfully; NtQueryInformationProcess NTSTATUS 0; ReadProcessMemory returned the complete 127,672-byte V6 namespace.
- Active namespace SHA-256: 5ba5041e11691e4228294e4c9c438ab5c8c4a6cb0b8b534bc0e9bd24e1acfbf7. 982 entries; hash factor 31; sorted hash table; 982/982 index coverage.
- On-disk .apiset section is 127,008 bytes / 981 entries and is not byte-identical to the active PEB map.
- Active vs R21/disk: 1 active-only entry (schemaext-win3-product-extension-clientcore; flags 4; no values), zero static-only entries, eight changed shared entries (six Hyper-V contract rows, two NTOS rows).
- The eight changed values are preserved in peb-apiset.json and active-namespace.json. Hyper-V hosts added in the PEB: computecore.dll, vmcompute.dll, computenetwork.dll, computestorage.dll, vmdevicehost.dll. NTOS: dtrace.sys is present only in the disk schema; vmsvcext.sys is present in the active PEB schema.
- 43/43 original contracts: 20 exact active entries and 23 unique hash-verified prefix matches; 0 ambiguous, 0 no-match. The 20 exact default-host mappings match R21 20/20. The 23 hash-verified candidate names and all alias/host/flags values match the R21 static prefix candidates 23/23.

The successful workflow is evidence capture, not production acceptance. The PEB offset and structures remain undocumented/private and build-pinned. This proves the current process's active schema contents, not file presence, export validity, loader search-order behavior, importer-specific selection in all processes, or system-image qualification.

NEXT: inspect the seven distinct host names introduced/removed by the eight changed entries at exact System32 / System32\drivers candidate paths only. Record existence, SHA-256, and current Authenticode status without loading any file. Historical revocation and trust admission remain separate closed gates.
