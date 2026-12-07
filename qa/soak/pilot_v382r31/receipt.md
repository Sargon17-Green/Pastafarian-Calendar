# V382R31 — exact-path observation of cng.sys imports

## Purpose

R30's static PE census found two new physical dependencies imported by cng.sys: hal.dll and symcryptk.dll. R31 checks the exact System32 and System32/drivers candidate paths for both, recording presence, SHA-256 and current Authenticode status.

## Frozen input

- R30 run: 47919403294
- R30 artifact: 16104573090
- R30 artifact SHA-256: 7b6fc9f1a0c24af90e7e7c7dd55b20eae6174c3976e356c5c2462d6b10ddfb79
- cng.sys SHA-256: 0d2ce674fef68d695945e3836cec22264160d6f92977417a6f437c4f6a56ae7f

## Exact scope

- System32/hal.dll
- System32/drivers/hal.dll
- System32/symcryptk.dll
- System32/drivers/symcryptk.dll

No recursive search, no alternate directories, no loading. If present, record size, SHA-256 before/after, version and current Authenticode signer/timestamp certificate metadata.

## Safety and interpretation

- No PE image mapping, LoadLibrary or execution.
- Authenticode is a current observation, not historical revocation proof.
- File presence does not prove loader search-order selection.
- No recursive dependency closure and no system-image admission.

Initial status: PREPARED_PENDING_RUN. Issue29 remains OPEN; all admission/credit flags remain false/zero; STOP_NEW_NATIVE_SOAK_DISPATCH=true.
