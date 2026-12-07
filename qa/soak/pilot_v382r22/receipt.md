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
