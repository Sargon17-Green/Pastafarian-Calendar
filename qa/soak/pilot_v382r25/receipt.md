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


## R25 attempt 2 — R24 artifact pin missing final hexadecimal nibble

Run 47915024563 passed the exact-parent guard and pinned-parser Git blob check. The R21 artifact was downloaded and verified. The R24 artifact's actual SHA-256 was 2d0712c1b5d696e003257676286e7d12e98e6970c5156f3a18988f37a68afb5d, but the workflow constant omitted the final character d, so it stopped before Python parsing. No host bytes were parsed. This is a manifest transcription error only.

The next commit corrects the R24 artifact SHA-256 in both workflow and Python receipt and corrects the canonical Git blob SHA-1 preimage terminator in the Python parser check. It does not change the pinned parser or PE analysis.


## R25 attempt 2 — R24 JSON metadata digest typo

Run 47915225401 passed the exact-parent guard, Git blob parser pin and both ZIP SHA-256 checks. Python stopped before parsing because the R24 JSON's self-reported r24ArtifactSha256 field omitted its final hexadecimal d, even though the downloaded R24 ZIP itself matched the correct pinned SHA-256 in the workflow. No host image was parsed.

The retry trusts the externally verified ZIP digest and checks the R24 artifact/run IDs in its JSON, rather than requiring a self-referential digest field inside that artifact. It also constructs the Git blob SHA-1 preimage with bytes([0]) to avoid source-escape ambiguity.


## R25 attempt 3 — incorrect expectation of R24's internal source fields

Run 47915456405 passed the exact-parent guard, parser Git blob pin, and both artifact ZIP SHA-256 checks. Python stopped before parsing because the R24 observation JSON identifies its upstream source as R23 (run 47912416639, artifact 16101817249), not as itself. The workflow had already verified the R24 ZIP digest externally. No host image was parsed.

The retry checks the actual R23 upstream run/artifact identity in the R24 JSON, retains the R24 ZIP SHA verification in the workflow, and uses the canonical Git blob preimage with bytes([0]).


## R25 attempt 4 — Windows checkout line endings versus canonical Git blob

Run 47915699494 passed the exact-parent guard, verified both evidence ZIPs, and verified the parser's Git blob SHA-1 with git rev-parse. Python then computed SHA-1 over the Windows working-tree bytes and got 7199ae623e57debf60e0fccb0244a80c1aa61ffb instead of the canonical blob 42fd3215ff40f55aa7efce028cecf8625855bd56. The difference is due to Git's Windows checkout line-ending conversion (CRLF); no PE parsing occurred.

The retry obtains canonical parser bytes with git cat-file blob, verifies the Git blob SHA-1 over those exact bytes, then confirms the working-tree file differs only by CRLF/LF normalization before importing it. The parser logic and input file set remain unchanged.


## R25 attempt 5 — Windows working-tree parser differs beyond line-ending normalization

Run 47915981813 verified the canonical Git object and both evidence ZIPs, but the working-tree parser bytes still differed from the canonical blob after CRLF/LF normalization. No PE file was parsed. This confirms the checkout transformation is not safely handled by comparing the working copy.

The retry no longer imports the Windows working-tree parser. It obtains the exact canonical bytes using git cat-file blob, verifies the pinned Git blob SHA-1, writes those canonical bytes to a temporary file, and imports that exact parser. The temporary source remains alive for the process lifetime. This removes checkout filters from the parser integrity path.


## R25 attempt 6 — successful static PE census of all seven changed hosts

Run 47916243936 completed SUCCESS; artifact 16102462475, ZIP SHA-256 6b5db0c54256987d92bb1c4416879ddab77c74568c84b06682381a1c2752824b. Pinned R20 parser Git blob SHA-1 was independently verified as 42fd3215ff40f55aa7efce028cecf8625855bd56 and imported from canonical Git object bytes. R21 and R24 input ZIP digests were verified.

All seven files parsed successfully, with zero parser errors. All are x64 PE32+ (machine 0x8664); five DLLs have IMAGE_FILE_DLL set and two SYS drivers do not. No PE image was mapped or executed.

- Normal import edges: 190
- Delay import edges: 24
- Export forwarders: 0
- Unique one-hop edges: 214
- 175 API-set contract edges (not resolved to physical hosts here)
- 19 edges to names already in R21's 41-image inventory
- 20 edges to names not in R21 inventory, representing 12 unique non-API-set names:
  combase.dll, container.dll, mpr.dll, ntoskrnl.exe, securekernel.exe, vid.dll, virtdisk.dll, vmsvc.dll, vmwpctrl.dll, wc_storage.dll, wer.dll, xmllite.dll.

All seven source host files remained byte-identical to the R24 SHA-256 values on the R25 runner. This is static PE metadata only; no recursive closure, loader search-order proof, system-image qualification, historical revocation or trust admission.

NEXT: observe those 12 non-API-set one-hop dependency names at exact System32 paths, recording presence, SHA-256 and current Authenticode status only. Do not recursively search or load them.
