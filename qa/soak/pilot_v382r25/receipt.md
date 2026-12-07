# V382R25 — static PE census of seven changed API-set host files

## Purpose

Parse the exact seven system files observed and hash-verified by R24 using the already-pinned R20 static PE parser. Capture PE architecture/characteristics, normal imports, delay imports and export forwarders. Compare one-hop dependency names against the R21 41-image inventory.

## Frozen inputs

- R21 artifact: 16094536537, SHA-256 3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820.
- R24 run: 47913993530, artifact 16102895764, SHA-256 2d0712c1b5d696e003257676286e7d12e98e6970c5156f3a18988f37a68afb5.
- Pinned parser: qa/soak/pilot_v382r20/static_pe.py, blob SHA 42fd3215ff40f55aa7efce028cecf8625855bd56.

## Scope and safety

- Exactly the seven R24 host files, only at their previously observed exact System32 / System32\drivers paths.
- Re-hash each file on the R25 runner and require byte equality with the R24 SHA-256 and size before parsing.
- Use only the pinned static parser; no PE image mapping, no LoadLibrary, no execution.
- Capture normal imports, delay imports, export forwarders and one-hop graph edges.
- Compare dependency names against the R21 41-image inventory; API-set names remain contracts, not resolved physical hosts.
- No recursive dependency closure and no claim of loader resolution.

The current Authenticode results from R24 remain current observations only. No historical revocation, trust admission, or system-image qualification is implied.

Initial status: PREPARED_PENDING_RUN. Issue29 remains OPEN; all admission and date-credit fields remain false/zero; STOP_NEW_NATIVE_SOAK_DISPATCH=true.


## R25 attempt 1 — parser pin compared Git blob SHA-1 to file SHA-256

Run 47914818903 stopped in the preflight guard before artifact downloads or PE parsing. The R20 parser pin 42fd3215ff40f55aa7efce028cecf8625855bd56 is a Git blob SHA-1, but the first workflow compared it with Get-FileHash SHA-256, producing 20dd0f1a98379858330eed1b7af3cdfc7cd0159d9ac92b87ff191d5cac10680e. No host image was read or parsed. This is a hash-algorithm mismatch in the preflight, not a parser integrity failure.

The retry verifies the parser using git rev-parse HEAD:path and independently computes the canonical Git blob SHA-1 inside Python before importing it.
