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


## R31 completed — both cng.sys imports present and currently signed

Run 47919778727 completed SUCCESS; artifact 16105306956, ZIP SHA-256 5696d221b3d0f7c03c07dc57264713a32af916997dd44243ec4164705b51a6d6. Windows Server 2025 build 26100 UBR 33828 AMD64.

- hal.dll: System32/hal.dll PRESENT, 30,192 bytes, SHA-256 ea149e43d6995139a4eca1e736db8a9649946230e08f45bc11b1ff4d47e30308, Authenticode Valid, hash stable.
- symcryptk.dll: System32/symcryptk.dll PRESENT, 62,936 bytes, SHA-256 3936d38ce7a459791731a4165c49086cff5a546790b27e8eb1be4af1d056e194, Authenticode Valid, hash stable.
- The two System32/drivers alternatives are absent; both primary System32 files are present.
- Zero observation errors.

This completes exact-path presence/current-signature observation for the direct physical imports of cng.sys. No file was loaded. The signer certificate for symcryptk.dll has NotAfter 2026-10-17, but current Authenticode status is Valid and a Microsoft timestamp signer is present; timestamp time was not extracted, so no historical-revocation conclusion is made.

## Chain checkpoint

The investigated static chain is now evidenced through cng.sys:
vmsvcext.sys -> vmsvc.dll -> cng.sys -> {ntoskrnl.exe, hal.dll, symcryptk.dll}.
securekernel.exe is also an import of vmsvc.dll and was present/signed in R26. Each arrow is a static import edge, not proof of actual loading. All newly discovered physical host files in this bounded chain have been found at exact paths and have current Authenticode Status Valid.

No recursive parse of hal.dll or symcryptk.dll has been performed; the one-hop dependency observation boundary is complete for the current branch scope. No loader search-order proof, API-set live loader resolution, historical revocation, trust admission or system-image qualification. Issue29 remains OPEN; all admission/credit fields remain false/zero; STOP_NEW_NATIVE_SOAK_DISPATCH=true.
