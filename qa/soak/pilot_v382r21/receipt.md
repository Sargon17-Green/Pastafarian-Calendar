# V382R21 API-set namespace and one-hop system dependencies — bounded SYS-host retry

## Accepted predecessor

R20 `fa17bc6d642ce7ba7136d04c0aa8306ec0bebd01`, run `47710459844`, job `146274698074` SUCCESS. Independent archive verification: artifact `16013440092`, 47,295 bytes, SHA-256 `7e35f98fbdab0c40bac0e0727aa4c7797237e4525b280974f40a7d4329f28346`, CRC 8/8. R20 reconstructed the graph from 186 images (Python 59, JDK 127, compiler 0): 1,106 normal descriptors, 15 delay descriptors, 3,860 forwarded exports, 98 unique names, exact graph-reference equality. 43 API-set names; 40 system paths observed, unchanged before/after hashes; 15 absent System32 names had distribution-basename candidates. Build 26100 UBR 33828. No actual mapped-image proof.

Pinned R20 archive SHA-256: `7e35f98fbdab0c40bac0e0727aa4c7797237e4525b280974f40a7d4329f28346`.

## First R21 attempt — NOT_ACCEPTED

Commit `de4210b94e47482c146374b73671716989b21a1a`, run `47711584625`, job `146278274308` FAILURE. Artifact `16013616891`, 984 bytes, SHA-256 `e1e9aa5ea860597bbb1f1f55860b89f4117bf95b93e326264ef962c6566fe67f`. The result receipt reports `ValueError('non-DLL host winaccel.sys')`; self-test was positive 1 / negative 5. The parser stopped while validating the on-disk API-set namespace, before saving `namespace.json` or scanning any system PE files. Contract mappings, missing files, parse errors and system-image outputs were empty. No target execution and no Native date calls.

Adjudication: the parser imposed a DLL-only extension rule on API-set value hosts. The observed namespace contains a `.sys` host candidate. This is a parser-scope defect, not evidence that the PE parser or the target application failed. The host must be retained and classified rather than silently discarded or treated as a DLL.

## Bounded retry

Branch: `qa/issue29-27-v382r21-api-set-system-dependencies`, based exactly on accepted R20 commit above. Four-file retry is guarded against that parent and the pinned R20 PE parser.

- Accept and classify `.dll` as `user-mode-dll` and `.sys` as `sys-driver-candidate`; keep rejecting unrecognized host extensions.
- Extend the parser self-test with a positive `.sys` host and a negative `.exe` host.
- For a `.sys` candidate, check only the exact `System32\\drivers\\name` and `System32\\name` paths. No recursive search.
- Reuse the pinned R20 PE parser to statically inspect any present driver candidate; record missing candidates explicitly.
- Observe Authenticode status and signer/timestamp certificate metadata for exact hashed files, including files in the two permitted directories. This remains a current signature observation, not a historical revocation verdict.
- Retain all 43 contract mappings, aliases, flags, exact hashes and one-hop import/forwarder relationships. Do not claim API loader resolution.

## Retry guard correction

The first SYS-host retry workflow attempt, run `47896544454`, stopped at the Git ancestry guard. The branch retained the original R21 preparation commit `de4210b94e47482c146374b73671716989b21a1a` in addition to the four retry commits, so `HEAD~4` was not the R20 base. The job stopped before Python; no namespace parse or PE scan ran. The guard now verifies that the exact R20 commit is the merge-base ancestor and compares the exact four changed paths from that base, rather than assuming a fixed number of commits.

## Second parser attempt — NOT_ACCEPTED

Run `47896723535`, job `146901179438`, FAILURE in the namespace parse step after the ancestry guard passed. Artifact `16092789401`, 998 bytes, SHA-256 `216fc7e64f1b1153ea96b0073c8b12cee740f424bfaac05da2598a500a18878d`. The prior `.sys` value was accepted; the next actual namespace value exposed another legitimate host suffix, `winspool.drv`, and the strict allowlist stopped with `unsupported API-set host extension winspool.drv`. No namespace snapshot, contract mappings or PE scan was produced; signature observation was skipped. This is the same narrow parser-validation issue, not a PE parser failure.

The next bounded retry explicitly classifies `.drv` as `user-mode-driver`, alongside `.dll` and `.sys`. The self-test now contains positive examples for all three suffixes and continues to reject `.exe`. `.drv` is checked in System32; `.sys` is checked in System32\\drivers then System32. No recursive search or arbitrary extension acceptance.

## Gates that remain closed

The on-disk `apisetschema.dll` namespace is not the active PEB namespace. This retry does not call the API-set loader, resolve KnownDLL/SxS search order, prove architecture-specific runtime selection, or map/execute target images. Current Authenticode observations do not prove historical revocation status or trust admission.

R21 remains OPEN / NOT_ACCEPTED until the retry artifact is reviewed. Issue29 remains OPEN; `historical_revocation_verified=false`, `trust_admitted=false`, `system_images_qualified=false`, `admitted_engines=0`, and Native / whole-year / independent credit remain zero. `STOP_NEW_NATIVE_SOAK_DISPATCH=true`.
