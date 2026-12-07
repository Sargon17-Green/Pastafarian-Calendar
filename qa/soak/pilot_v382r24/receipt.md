# V382R24 — exact-path observation of changed API-set hosts

## Purpose

R23 captured the current process's active PEB API-set namespace and identified eight entries whose host values differ from the on-disk schema. R24 observes only the distinct nonempty host names involved in those eight entries, using exact System32 / System32\drivers candidate paths. It does not load any file.

## Frozen inputs

- R21 static namespace artifact: 16094536537, SHA-256 3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820.
- R23 active PEB artifact: run 47912416639, artifact 16101817249, SHA-256 be5c19b8e75cb3d2957707ed7f9cc7357143fd22c4d415bf5a4800180435d1e2.
- R23 active namespace: V6, 982 entries, 127,672 bytes, build 26100 UBR 33828.

## Scope

The observer derives the eight changed shared entries from the R21 and R23 JSON evidence, then inspects the exact nonempty host names found on either side. Expected unique names are:
- computecore.dll
- vmcompute.dll
- computenetwork.dll
- computestorage.dll
- vmdevicehost.dll
- vmsvcext.sys
- dtrace.sys

Exact candidate locations only:
- .dll and .drv: %SystemRoot%\System32\<name>
- .sys: %SystemRoot%\System32\drivers\<name>, then %SystemRoot%\System32\<name>

For each present exact path, record file size, modification time, SHA-256 before and after signature observation, file/product version, current Authenticode status, signer certificate and timestamp certificate metadata. Missing files are recorded. No recursive search.

## Safety and interpretation

- No LoadLibrary, no PE image mapping, no target module loading, no execution.
- Authenticode is a current signature/trust observation only; it does not prove historical revocation state or project trust admission.
- File existence at a candidate path does not prove Windows loader search-order selection.
- A Valid signature does not close system-image qualification by itself.
- No Native date calls, no Soak, no production admission.

Initial state: PREPARED_PENDING_RUN. Issue29 remains OPEN; all admission/credit flags remain false/zero; STOP_NEW_NATIVE_SOAK_DISPATCH=true.


## R24 attempt 1 — PowerShell automatic variable collision

Run 47913227142, commit 142f776c8b7843cfe738af4892a276113afa37a9. R21/R23 artifact downloads and SHA-256 checks passed; exact-parent and changed-path guards passed. The observer stopped immediately because PowerShell reserves the automatic variable $Host (case-insensitive), and the script attempted to assign to $host. No host file was inspected, no signature query ran, and no target module was loaded. This is a local script naming defect only.

The retry renames the local variable to $hostName and computes signer/timestamp certificate summaries before building the output record. The host list, exact paths and read-only observations are unchanged.


## R24 attempt 2 — generic-list enumeration defect

Run 47913686410, commit e99722254967f16a9f67ff9bb1860db870480901, artifact 16100702991, ZIP SHA-256 5aaf415edaeec19583b32981c38e60f2e13063f1a31b78b5a67ef98027c1aeb1. The workflow and observer completed, but the output showed only one empty host group containing all eight source records. PowerShell passed the generic List as one object to Group-Object instead of enumerating its members. Consequently no file paths were checked and no Authenticode calls ran. This is a collection-materialization defect, not a finding that files are missing.

The retry explicitly materializes List.ToArray() before grouping and before all totals. It asserts that the exact seven expected unique host names are present before checking paths.
