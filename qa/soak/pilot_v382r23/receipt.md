# V382R23 — API-set v6 hash-prefix lookup replay

## Question

R21 and R22 used exact full-name dictionary lookup and therefore reported 23 of 43 requested contract names as missing in both the on-disk and active PEB namespace. R22 then showed that the active PEB map and on-disk schema are different snapshots, but those 23 names remain absent under full-name lookup.

R23 tests the actual v6 namespace hash-table lookup model rather than full-name dictionary lookup. It must verify the raw sorted hash table, its indices, the `HashNameLength` prefix comparison, and the resulting value entries in both snapshots.

## Frozen inputs

- R21 run `47897031732`, artifact `16094536537`, 55,093 bytes, SHA-256 `3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820`.
- R22 run `47899326843`, artifact `16093389665`, 33,213 bytes, SHA-256 `7fb2632ac49b38b63a3cf10fba90cab7d684c0dd7e9c4eabe6303246d2e9c9e0`.
- R22 active PEB namespace bytes SHA-256 `5ba5041e11691e4228294e4c9c438ab5c8c4a6cb0b8b534bc0e9bd24e1acfbf7`.
- Required runner build Windows 10.0.26100, UBR 33828; on-disk `apisetschema.dll` SHA-256 `e4e111f07f5f2fb357ef9dba5acc17872a58161876b24c3548aa30de3082c8fd`.
- Parser locks: R21 schema parser blob `16aa5a7ed72fc84107e2f297b23138945bad3b62`; R20 static PE parser blob `42fd3215ff40f55aa7efce028cecf8625855bd56`.

## Lookup model under test

Pinned reference: [WinObjEx64 ntldr.c, commit da737fe22736917446869138deb2809d85834d91](https://github.com/hfiref0x/WinObjEx64/blob/da737fe22736917446869138deb2809d85834d91/Source/Shared/ntos/ntldr.c). Its `ApiSetpSearchForApiSet` / `ApiSetpSearchForApiSetHost` code is identified as reconstructed from internal `ntdll` functions. It is reverse-engineered evidence, not an official stable Windows API contract.

For each requested `api-*.dll` name, the replay:
1. Removes `.dll` and the final minor-version component after the last hyphen.
2. Computes the 32-bit hash iteratively using the namespace `HashFactor` and lower-case UTF-16 characters.
3. Binary-searches the sorted `API_SET_HASH_ENTRY` table and checks the selected namespace entry index.
4. Requires the entry's `HashNameLength` to equal the request-prefix length in UTF-16 bytes and compares that prefix with the stored entry name.
5. Reads the default value and any parent-name alias values without executing the Windows loader.

The R21 system-image records are used only to inventory importing module names and relation types, and to identify exact host-image candidates. Alias matches are recorded separately from the default value; no runtime load result is claimed.

## Acceptance of this diagnostic

R23 is considered a successful static replay only if all 43 requests produce one unique hash-table hit in both namespaces, no request-hash collisions occur, all selected entry names and values agree between active PEB and disk snapshots, and all raw bounds/index checks pass. It must report exact-name hits separately from prefix-only hits, plus parent aliases and source-image references.

## Boundaries

No Windows loader function is called. No DLL or driver is loaded or executed. No process memory is written. No Native calendar calls or Soak tests are performed. A successful replay is evidence of the v6 lookup algorithm applied to captured namespace bytes, not proof of a particular runtime load event, historical revocation, trust admission, or production qualification.

R23 is OPEN / NOT_ACCEPTED until its artifact and logs are reviewed. Issue29 remains OPEN; `historical_revocation_verified=false`, `trust_admitted=false`, `system_images_qualified=false`, `admitted_engines=0`, and `STOP_NEW_NATIVE_SOAK_DISPATCH=true`.
