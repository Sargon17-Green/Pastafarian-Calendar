# V382R30 — static PE census of cng.sys

## Purpose

R29 found cng.sys at the exact System32/drivers path and recorded a current Valid Authenticode status. R30 parses those exact bytes using the pinned R20 static PE parser, after rechecking size and SHA-256 on the R30 runner. Capture normal imports, delay imports and export forwarders.

## Frozen inputs

- R29 run: 47918452294
- R29 artifact: 16105195711
- R29 artifact SHA-256: f92eaad4a68bb8a39f01c2ceef0dbe1bc9f4f64e2a3a5cb1d43f4422a5f21a7d
- cng.sys SHA-256: 0d2ce674fef68d695945e3836cec22264160d6f92977417a6f437c4f6a56ae7f
- R21 artifact: 16094536537, SHA-256 3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820
- R25 artifact: 16102462475, SHA-256 6b5db0c54256987d92bb1c4416879ddab77c74568c84b06682381a1c2752824b
- Pinned R20 parser Git blob SHA-1: 42fd3215ff40f55aa7efce028cecf8625855bd56

## Scope and safety

- Exact path only: System32/drivers/cng.sys.
- Re-hash and require byte equality with R29 before parsing.
- Static PE metadata only: machine, PE32+, DLL characteristic, normal imports, delay imports and export forwarders.
- Compare one-hop dependency names with R21's 41-image inventory and R25's existing graph.
- No image mapping, no LoadLibrary, no execution, no recursive closure.

Initial status: PREPARED_PENDING_RUN. Issue29 remains OPEN; all admission/credit flags remain false/zero; STOP_NEW_NATIVE_SOAK_DISPATCH=true.
