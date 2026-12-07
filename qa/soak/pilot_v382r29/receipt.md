# V382R29 — exact-path observation of cng.sys

## Purpose

R28's static PE census found that vmsvc.dll imports cng.sys as a normal dependency. R29 checks only the two standard exact System32 candidate paths for a SYS image, recording existence, SHA-256 and current Authenticode status.

## Frozen input

- R28 run: 47918041577
- R28 artifact: 16105195221
- R28 artifact SHA-256: c7b23ba2d8185ea16eecf9f24e271e3419bb00a365d06784f1cacdda97c24a3f
- vmsvc.dll SHA-256: d41a939ed0331fbcabcdfe0d87020a5e71ee1eefc50cb5f23baf60f3b60d5416

## Exact scope

- %SystemRoot%/System32/drivers/cng.sys
- %SystemRoot%/System32/cng.sys

No recursive search, no alternate directories, no loading. If present, record size, SHA-256 before/after, file version and current Authenticode signer/timestamp certificate metadata.

## Safety and interpretation

- No PE image mapping, LoadLibrary or execution.
- Authenticode is a current observation, not historical revocation proof.
- File presence does not prove loader search-order selection.
- This remains a one-hop dependency observation, not recursive closure.
- No Native date calls, no Soak, no production admission.

Initial status: PREPARED_PENDING_RUN. Issue29 remains OPEN; all admission/credit flags remain false/zero; STOP_NEW_NATIVE_SOAK_DISPATCH=true.
