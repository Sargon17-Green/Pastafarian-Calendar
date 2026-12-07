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


## R29 completed — cng.sys found and currently signed

Run 47918452294 completed SUCCESS; artifact 16105195711, ZIP SHA-256 f92eaad4a68bb8a39f01c2ceef0dbe1bc9f4f64e2a3a5cb1d43f4422a5f21a7d. Windows Server 2025 build 26100 UBR 33828 AMD64.

- System32\drivers\cng.sys: PRESENT, 974,448 bytes, version 10.0.26100.33822, SHA-256 0d2ce674fef68d695945e3836cec22264160d6f92977417a6f437c4f6a56ae7f, Authenticode Valid, hash stable before/after.
- System32\cng.sys: MISSING (expected fallback absent).
- Zero observation errors.

This resolves the physical file-presence check for the cng.sys normal import from vmsvc.dll. No module was loaded. NEXT: static-parse the exact cng.sys bytes with the pinned R20 parser and capture its direct imports/delay imports/forwarders; no recursive closure.
