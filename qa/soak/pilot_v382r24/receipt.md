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


## R24 attempt 3 — exact changed-host file and current signature observation complete

Run 47913993530, commit 4e0565ae94026712a282aff398bb5562fbce1f3a, artifact 16102895764, ZIP SHA-256 2d0712c1b5d696e003257676286e7d12e98e6970c5156f3a18988f37a68afb5d. Workflow/job completed SUCCESS. Windows Server 2025 Datacenter build 26100 UBR 33828 x64.

The corrected observer materialized the source list before grouping and checked seven unique host names at exact candidate paths:
- computecore.dll — C:\Windows\System32, 1,031,496 bytes, SHA-256 1fbe13891acf20a5800f2091fdecc5858140845686da7a94093cd6bf5b2a2bc4, Authenticode Valid.
- computenetwork.dll — System32, 131,072 bytes, SHA-256 fea922c83fa1ad100442c2b5aa1a85b843a01bae99ddb3608a8e8db9da4430ec, Valid.
- computestorage.dll — System32, 482,680 bytes, SHA-256 86dfb4093d5cb1cd8db7893667264835a40c3c9e9fd8030119b08e9bdce21313, Valid.
- vmcompute.dll — System32, 847,200 bytes, SHA-256 b31be117c253f3761a6228125984619c77ae3615d598add660df8074741e08ca, Valid.
- vmdevicehost.dll — System32, 266,240 bytes, SHA-256 28121bcb7cb007a1e73c16897454da443ef171a01e663c93cd5a2bec5a71f10, Valid.
- dtrace.sys — System32\drivers, 224,608 bytes, SHA-256 1f6098c2a9b690bc105b2ce3a35522aec6a4684980aef7fc7507acae096d94ec, Valid. This is the disk-only/old static host.
- vmsvcext.sys — System32\drivers, 50,592 bytes, SHA-256 e9032aa040101a7bf603868cb07b739525c9648bd939fcec1627adde11c13b25, Valid. This is the active PEB host.

Totals: 7 unique hosts, 7 existing primary paths, 7/7 Authenticode Valid, 7/7 SHA-256 unchanged before/after signature observation, zero observation errors. Two missing paths are only the secondary System32 fallback for the two .sys files; both primary System32\drivers paths exist. No host was loaded.

All seven hosts were absent from R21's previous 41-image PE inventory; they are new evidence candidates. The vmsvcext.sys signer certificate has NotAfter 2026-06-17, while Get-AuthenticodeSignature reports Valid and a Microsoft timestamp signer is present. The timestamp time itself was not extracted; do not infer the signing time or historical revocation result from this observation.

NEXT: run the exact pinned R20 static PE parser (blob 42fd3215ff40f55aa7efce028cecf8625855bd56) against the seven verified bytes, capture machine/PE32+ / DLL characteristics and normal imports, delay imports and export forwarders. No image mapping or execution. Then decide which newly observed one-hop dependencies require further exact-path observation.


## R24 final adjudication — seven exact host files present and currently signed

Run 47913993530 completed SUCCESS; artifact 16102895764, SHA-256 2d0712c1b5d696e003257676286e7d12e98e6970c5156f3a18988f37a68afb5d. The first two R24 attempts were harness defects (reserved $Host variable, then generic-list grouping); no file observations were made in those attempts. Attempt 3 used explicit List.ToArray() materialization and completed all observations.

Seven distinct hosts were found at their expected primary exact paths. All seven files returned Authenticode Status Valid; all seven SHA-256 values were identical before and after signature observation; zero observation errors. Two MISSING records are only the unused System32 fallback path for dtrace.sys and vmsvcext.sys; both actual System32\drivers files were present. The seven files were not among R21's earlier 41 scanned PE images.

Important caveat: vmsvcext.sys has a signer certificate NotAfter date of 2026-06-17, while the current Authenticode status is Valid and a Microsoft timestamp signer certificate is present. The timestamp signing time was not captured. No historical revocation or trust admission is claimed.

NEXT: parse these exact seven bytes using the pinned R20 static PE parser and capture normal imports, delay imports and export forwarders. Keep this one-hop census separate from loader resolution and system-image admission.
