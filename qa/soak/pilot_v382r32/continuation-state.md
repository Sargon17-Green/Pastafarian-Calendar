# Issue29 / Parent #27 — continuation checkpoint (2026-12-07)

## Executive state

This is a documentation-only continuation checkpoint on a QA branch. No main, merge, release, or production changes were made. No Native date calls or Soak executions were made. New Native/Soak dispatch remains halted.

**Issue29 remains OPEN.** These audits establish static evidence and current file observations only. They do not close loader resolution, historical certificate revocation, trust admission, system-image qualification, or production acceptance.

## Kotlin 1.9.0 static binary evidence

- Exact source matches: Android Extensions 49/49; Parcelize 7/7 at JetBrains tag v1.9.0.
- Distribution compiler JARs use runtimeJar(); Maven embeddable artifacts use runtimeJar(rewriteDefaultJarDepsToShadedCompiler()), with ShadowJar/ASM relocation.
- Full comparison: 344/344 common classes have normalized structure and parsed attribute-value equality.
- Semantic instruction comparison: 2,265/2,265 method bodies equal.
- Byte-identical classes: 0/344. This is explained by packaging/constant-pool serialization/order differences, not a byte-for-byte identity claim.
- Three residual constant-pool differences were found to be unused by parsed attributes or method instructions.
- No JVM class loading/verifier run or functional integration test. Status remains CLASSFILE_STRUCTURE_CAPTURED_NOT_ADMITTED.

Evidence: run 47894858493, artifact 16091379742.

## Windows API-set namespace

R21 static on-disk schema capture: run 47897031732, artifact 16094536537.
R22 documented GetApiSetModuleBaseName calls returned E_NOTIMPL for the 43 original contracts on this runner, so the supported API path was unavailable.
R23 read the current process PEB ApiSetMap (private/undocumented offset 0x68) as a bounded observer-only fallback:
- Active V6 namespace: 982 entries, 127,672 bytes, hash factor 31, 982/982 hash index coverage.
- On-disk .apiset section: 981 entries; not byte-identical to the active PEB schema.
- Relative to disk: one active-only schema extension entry and eight changed shared entries (Hyper-V and NTOS).
- 43 original contracts: 20 exact entries + 23 unique hash-verified prefix candidates; 0 ambiguous, 0 missing.
- 20/20 exact host values match R21; 23/23 prefix candidate names and alias/host/flags values match the R21 static candidates.
- This captures current-process namespace contents, not a supported loader-resolution call or proof of actual module loading.

Evidence: run 47912416639, artifact 16101817249.

## Changed host files and static PE census

R24: seven unique host names from the eight changed API-set entries were found at exact candidate paths. All 7/7 current Authenticode statuses were Valid and 7/7 hashes remained stable. vmsvcext.sys signer certificate NotAfter was 2026-06-17, but the current signature result was Valid and a timestamp signer was present; timestamp time was not extracted.

R25: all seven host files parsed with the pinned R20 static PE parser (Git blob SHA-1 42fd3215ff40f55aa7efce028cecf8625855bd56):
- 7/7 x64 PE32+ (machine 0x8664); five DLLs, two SYS files.
- 190 normal import edges, 24 delay import edges, 0 forwarders.
- 214 unique one-hop edges: 175 API-set contracts (not resolved here), 19 names in the R21 inventory, 20 edges to 12 new physical module names.

R26: 11/12 new non-API-set module names were found in System32 and currently signed. The remaining vmsvc.dll was absent from System32, but R27 located it in System32/drivers.

R27: vmsvc.dll present at System32/drivers/vmsvc.dll, 107,584 bytes, SHA-256 d41a939ed0331fbcabcdfe0d87020a5e71ee1eefc50cb5f23baf60f3b60d5416, Authenticode Valid. Hyper-V feature Installed; vmms and vmcompute Running. vmsvcext service registry entry absent. No loader claim.

R28: vmsvc.dll static PE census: x64 PE32+; normal imports cng.sys and securekernel.exe; no delay imports or forwarders.

R29: cng.sys present at System32/drivers/cng.sys, 974,448 bytes, SHA-256 0d2ce674fef68d695945e3836cec22264160d6f92977417a6f437c4f6a56ae7f, Authenticode Valid.

R30: cng.sys static PE census: x64 PE32+, IMAGE_FILE_DLL characteristic TRUE despite .sys extension; 3 normal imports (ntoskrnl.exe, hal.dll, symcryptk.dll), no delay imports or forwarders. The DLL characteristic bit is not used as a driver/user-mode classifier.

R31: hal.dll and symcryptk.dll both found in System32, both Authenticode Valid, hashes stable. Their System32/drivers alternatives were absent.

The evidenced static chain is:
vmsvcext.sys -> vmsvc.dll -> cng.sys -> {ntoskrnl.exe, hal.dll, symcryptk.dll}
vmsvc.dll also imports securekernel.exe, which was observed in R26.

Every arrow is a static import edge, not proof that Windows loaded the module. No PE image mapping or execution occurred. No recursive parsing of hal.dll or symcryptk.dll was done.

## Current gates

| Gate | State |
|---|---|
| Kotlin source provenance | Static source matches complete |
| Kotlin binary comparison | Static normalized/semantic match; not byte-identical |
| API-set static namespace | Captured |
| Active PEB namespace | Captured via private observer; not supported loader API |
| API-set actual loader mapping | NOT VERIFIED |
| Changed-host file presence/current signatures | Captured for bounded scope |
| Direct cng.sys imports | Files observed and currently signed |
| Historical certificate revocation | NOT VERIFIED |
| Trust admission | FALSE |
| System-image qualification | FALSE |
| Admitted engines | 0 |
| Native date calls / whole-year credit / independent credit | 0 / 0 / 0 |
| Native/Soak dispatch | STOPPED |
| Production acceptance | NOT APPROVED |

## Next work

Preserve this one-hop evidence boundary. If additional scope is approved, the next read-only extension would be static parsing of hal.dll and symcryptk.dll and then a separately bounded decision about whether to extend dependency closure. Do not infer loader resolution from namespace values or file presence. Historical revocation and trust admission remain separate tasks. No Native/Soak dispatch until the governing halt is formally dispositioned.

## Reproducibility

Each stage's source, workflow, receipt and artifacts are retained in the QA branches:
- R23: qa/issue29-27-v382r23-readonly-peb-apiset
- R24: qa/issue29-27-v382r24-changed-host-observation
- R25: qa/issue29-27-v382r25-changed-host-pe-census
- R26: qa/issue29-27-v382r26-onehop-host-observation
- R27: qa/issue29-27-v382r27-vmsvc-resolution-check
- R28: qa/issue29-27-v382r28-vmsvc-pe-census
- R29: qa/issue29-27-v382r29-cng-dependency-observation
- R30: qa/issue29-27-v382r30-cng-pe-census
- R31: qa/issue29-27-v382r31-cng-import-file-observation

This checkpoint does not alter the governing project contract or any admission flags.
