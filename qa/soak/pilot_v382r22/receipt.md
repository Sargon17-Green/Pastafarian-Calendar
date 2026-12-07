# V382R22 — active API-set namespace query (observer-only)

## Purpose

Query the API-set schema of the running Windows system through Microsoft's documented GetApiSetModuleBaseName API, for the exact 43 API-set contracts captured by R21. This tests the live schema rather than inferring mappings from the on-disk apisetschema.dll namespace.

## Frozen input evidence

- R21 run: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47897031732
- R21 artifact: 16094536537, v382r21-schema-47897031732.zip
- Artifact SHA-256: 3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820
- Input file: contract-mappings.json, exactly 43 distinct contract names.
- R21 OS: Windows build 26100, UBR 33828, x64.
- Static R21 status: STATIC_NAMESPACE_AND_ONE_HOP_CAPTURED_NOT_ADMITTED.

## Microsoft API contract

Microsoft documents GetApiSetModuleBaseName as a query against the API-set schema of the running system. It returns the recorded host base name; it does not search the file system, prove the host file exists, load the host, or inspect exports.

The API is carried by api-ms-win-core-apiquery-l2-1-1 and is not present on every system. The observer therefore:
1. Dynamically loads only the query-support contract api-ms-win-core-apiquery-l2-1-0.dll.
2. Resolves IsApiSetImplemented and asks whether api-ms-win-core-apiquery-l2-1-1 is implemented.
3. Only if that check succeeds, loads the query-support contract api-ms-win-core-apiquery-l2-1-1.dll and resolves GetApiSetModuleBaseName.
4. Queries the 43 original contract names. For each, records both the availability result and the HRESULT/host returned by the schema query.
5. Compares returned hosts with R21's exact default-alias hosts only where R21 had an exact namespace entry. Nonexact R21 prefix candidates are not promoted to proven loader mappings.

The .dll suffix is retained for GetApiSetModuleBaseName inputs as found in PE import tables; IsApiSetImplemented receives the conventional suffix-free form.

## Scope and safety

- Observer-only. No project target DLL, compiler, converter, or runtime engine is loaded or executed.
- The only dynamically loaded modules are the two Windows API-query support contracts, and the second is loaded only after the documented availability test.
- No recursive dependency scan, no export inspection, no target image mapping, no Native date calls, no Soak, no trust admission.
- The function has no importer-name parameter; it cannot resolve importer-specific alias values. Such limitations remain explicit.
- The workflow is bounded to five minutes and checks out the exact R21 parent.

## Acceptance

This is evidence capture only. A successful workflow does not mean all 43 contracts resolve, does not qualify Windows system images, and does not close historical-revocation, trust, system-image, or production gates.

## Initial state

PREPARED_PENDING_RUN. No V382R22 query has run yet.


## R22 attempt 1 — API available, PowerShell delegate marshalling NOT_ACCEPTED

Run 47908365171, commit 1a81e77fb63989aaa85a31e3e5ad45fd3640c953, artifact 16099673234. Artifact ZIP SHA-256 1e5e067d0833e19f9e7d576130334e1cf694986202d331acc8c56704f6dd4661; 1,291 bytes.

The exact R21 artifact was downloaded and SHA-256 verified. Runner was Windows Server 2025, build 26100 UBR 33828, AMD64, 64-bit — matching R21 exactly. Both API-query contracts loaded and both exports resolved. IsApiSetImplemented returned TRUE for the optional query API and for all 43 original contracts.

The first PowerShell-to-delegate invocation of GetApiSetModuleBaseName failed with a PowerShell dynamic binder ArgumentException ("Argument types do not match"). No host mapping was accepted; queryCount remained zero. The run did not load any project target module or execute any target. This is a measurement-harness defect, not a Windows API-set result.

## R22 bounded correction

The retry moves both native delegate invocations into small C# wrapper methods, removing PowerShell's out/ref and delegate binder from the ABI boundary. It also materializes the 43 collected records through List.ToArray() and preserves per-contract call exceptions in the JSON output. Workflow guard remains pinned to the exact R21 parent and exact three-file diff; no Native/Soak dispatch.

Current state: R22 observer retry prepared, awaiting one bounded Windows run. All Issue29 admission and credit fields remain false/zero; STOP_NEW_NATIVE_SOAK_DISPATCH remains true.


## R22 attempt 2 — exact Microsoft loading policy and suffix-free contract form

Run 47909154683, commit f8a59cd5b95ba4f433a6e1b21eda8f87610d9820, artifact 16100650807. Artifact ZIP SHA-256 5183830dd1fec95c971ee3eb8a5552a4f88f481c9027110c1e6c119bca50c7e9; 1,770 bytes.

The C# ABI wrapper removed the first attempt's PowerShell binder defect. The active API-query modules and exports were resolved; all 43 source contracts returned IsApiSetImplemented=TRUE. All 43 GetApiSetModuleBaseName calls returned HRESULT 0x80004001 (E_NOTIMPL), with no host name. Runner build 26100 UBR 33828 exactly matched R21. No target modules were loaded and no target code executed.

The next bounded diagnostic aligns exactly with Microsoft's published sample: use LoadLibraryExW with LOAD_LIBRARY_SEARCH_SYSTEM32 (0x800), and pass the conventional suffix-free contract name to GetApiSetModuleBaseName. It also runs a single suffix-form parity probe for the first known exact contract. This distinguishes a loader-search-policy/input-form issue from a function implementation that consistently returns E_NOTIMPL. If E_NOTIMPL persists, stop retrying this API and mark the supported live query unavailable in practice on this runner; do not interpret TRUE from IsApiSetImplemented as a function-level capability guarantee.


## R22 attempt 3 — preflight parser error, no query executed

Run 47909721565, commit 957434a3ff1dad50de2ebd08926d0960175e267a. The exact R21 ancestry and three-file guard passed, and the frozen artifact was fetched. PowerShell rejected the edited observer script at parse time because a JavaScript replacement operation truncated the regex literal in the generated file. No observer code ran and no API query was attempted. No target modules were loaded or executed. This is a source-generation defect only.

The next commit restores the last valid C# wrapper and applies the suffix-free/System32 change with literal-safe replacement. This is the final bounded test of the documented API path before closing it as unavailable-in-practice on this runner if E_NOTIMPL persists.


## R22 final adjudication — documented API returns E_NOTIMPL on pinned runner

Run 47909970100, commit 74e3dc63680569d78f2b88d6a84b718b1a9f4fef, artifact 16099638037. Artifact ZIP SHA-256 9ed1535d7a1f084eac521bfa56927a6afe56516724b23eb9face682e2349d23f.

The final bounded retry followed Microsoft's published sample exactly for module search policy: LoadLibraryExW with LOAD_LIBRARY_SEARCH_SYSTEM32 (0x00000800), and suffix-free contract names. A separate suffix parity probe repeated the first contract with .dll. Runner remained Windows Server 2025 build 26100 UBR 33828 x64. Both query-support API sets loaded as KERNELBASE.dll with SHA-256 144a2c1d4a22f595c7d40989c49a12a23df8ff1fb1fa4c03f1b9ae9757e77004; both exports resolved. IsApiSetImplemented returned TRUE for all 43 contracts. GetApiSetModuleBaseName returned E_NOTIMPL (0x80004001) for all 43 suffix-free calls and also for the .dll parity probe. No host name was returned.

Adjudication: the supported query API is present as a contract/export but is unusable in practice on this pinned Windows Server 2025 runner. Do not interpret IsApiSetImplemented TRUE as proof that the host-name API is implemented, and do not interpret E_NOTIMPL as a contract mapping failure. Close the GetApiSetModuleBaseName path here; no further retries of this API.

NEXT: V382R23 evaluates a separate read-only observer of the current process PEB ApiSetMap. It uses the build-pinned x64 PEB offset 0x68 and V6 namespace structures, validates the map bounds, compares the live map bytes to the on-disk .apiset section and R21 parsed namespace, and reports 43 original contract exact/hash-prefix candidates. This is undocumented/private-layout evidence, not a supported production API and not automatic loader-resolution or system-image admission. Keep all gates closed.
