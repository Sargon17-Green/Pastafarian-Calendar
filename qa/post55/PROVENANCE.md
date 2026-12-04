# Post55 independent validation provenance

Scope: phase-only oracle and Linux external import, not a complete independent date oracle or release gate.

* Normative mathematics: main README at commit 56bc4173aae4975ded019ef5ab5a36249f1424df, blob 74c424b44eadd4ece3f29072ddbf873236557604, sections A–AC. AC.1 is normative; AC.2 is historical mutant only.
* Phase oracle uses JavaScript native BigInt and equations A–K; no V source imports. Foundation checkpoint compares 26 primitive fields; the six historical mutant bowls must also reproduce and differ from canonical bowls.
* Amharic literal candidate catalog: docs/SOURCE_LANGUAGE_CATALOG.md at commit 3135ccfd5a391e1bdfb032490e97aaa3cbff17ea, blob d1560db426a6a9a2e6abb46d00ff8b89c270e140, version 1.3.1. Section AA makes the Stage1 frozen source-language catalog authoritative; independent approval/early history of these exact strings is not yet established.
* External consumer foundation fixture uses AC.1 indices 10 and 20 and the literal documented Amharic spellings, not candidate lookup helpers. It checks a distinct module with an explicitly isolated search path and a missing-module negative control. This is not a claim of independent catalog provenance.
* Complete date oracle (L–X), approved catalog lineage, and ordered 31-case corpus remain NOT_RUN / NOT_GENERATED. Do not use the phase checkpoint as a full-date oracle.
* The external smoke has 120-second command deadlines and measures peak RSS; it does not certify the separate corpus process-group 2 GiB cap.


## Superseding evidence addendum — 2026-12-02

This addendum supersedes the status-only statements above that said the complete date oracle and ordered 31-case candidate were NOT_RUN / NOT_GENERATED. Those statements remain valid as a historical snapshot of the earlier phase-only checkpoint; they are not the current Post55 status.

### Normative source and independent oracle

* Normative mathematics remains the main README at commit 56bc4173aae4975ded019ef5ab5a36249f1424df, blob 74c424b44eadd4ece3f29072ddbf873236557604, sections A–AC. AC.1 is normative; AC.2 is the historical mutant.
* The independent oracle source set was pinned by the frozen numeric expected file: corpus.json SHA-256 3551c96dcdb73cada70e60919d0b70d049d0ac95e6f3edd6f6c4565c26572905; phase_oracle.js d6b8ec5f9c67453dc9bf6cb61ab9557fe8dce805234fb6d3f790f0f2329bf5f7; partial_date_oracle.js 8326350e48664a1ba8c834c53c9bfe21b1dc370807210c7331b7021527d41db6; date_oracle.js 28dc1f9f68ec6dce8b4b8f018a40e2688962c6453f190fca3c6675a23901af05; and bounded_oracle.py 72f8356c019e7fd9f15c75a5810d2dee6f38e5c902f020e4a1ddccef3c71f2f6.
* The date oracle uses JavaScript BigInt and an ordered-last-occurrence insertion recurrence for the month weave; it does not import V production code. Independent exhaustive small-state checking passed 120/120 geometries and 3,940/3,940 ranks. AC.1 passed 10/10 dates and 50/50 numeric fields. The six AC.2 mutant bowls remain historical-only and are not treated as canonical results.
* The numeric expected file is a separate artifact, not generated from candidate output. Its SHA-256 is 66726a0cbc1eb87aa6a960c9b475c2bc69a334aff76263ea593d2f063187ff0d. The frozen corpus file itself remains unchanged, including expected_status: NOT_GENERATED; that field describes the corpus file's lack of embedded expected outputs, not a claim that the later candidate was NOT_RUN.

### Approved catalog mapping

The owner decision dated 2026-11-30 explicitly restored cutlet index 8 to ቄጠማ and retained the approved month spellings at indices 1 ሸክላ, 8 ካርሹማቭ, 30 ዝፍት, 31 መብራት, and 36 ሱሳ. The approved documentation commit is 3dac90a39dd99b0a2f950351c0bd40ec21b8f213; docs/SOURCE_LANGUAGE_CATALOG.md blob 889e89aaf273a3cd43a50366314cffe061444202; pastafari/source_language_catalog.v blob d6ff3e6452e363f9f1b25773f8ebcb9084e0bd89; the lock SHA-256 is 76073248c70cd907a09c503a6c4705e5c04cf5d53a6534c1ea070104297e606b. The candidate harness pins these exact commits/blobs and derives the five output names from the approved documentation only; it does not reverse-map candidate output through candidate lookup helpers.

### Bounded candidate evidence

* Candidate branch HEAD: 5b92a19cd10359098852fe38d51d0f42614de69a. Candidate run 46530447169, job 142242633260, completed SUCCESS (attempt 1).
* The candidate artifact is ID 15433836287, size 33,087 bytes, GitHub digest / independently recomputed SHA-256 95115ab5eedf66baf9957f564f540625e3e6084116b4dccdcc0d3646648671b7, expiry 2027-02-28T22:46:52Z.
* The frozen numeric artifact is ID 15301562090, size 26,127 bytes, GitHub digest / independently recomputed SHA-256 eea40dca82d0fb900e04860b12f953aa3126166ebc92f822872dc5b19e2af854, expiry 2027-02-27T07:56:22Z.
* Candidate result: 31/31 cases and 155/155 public fields exact UTF-8. expected-mapped.json SHA-256 is e4418a2389ba3fde1e50409d9d1591853c6450f3555be4c1cdab19118ee1fa8c. Worst case was case 27 at 115.166 seconds (4.834 seconds below the 120-second limit); the cgroup-v2 `memory.peak` was 471,552,000 bytes in case 16; this is a cgroup memory peak, not per-process RSS.
* Each candidate case ran in a fresh sequential process with memory.max=2147483648, memory.swap.max=0, memory.oom.group=1, a 120-second watchdog, and zero retries. All 31 case records show PASS, cgroups empty, no orphan after parent, and zero memory-event deltas. Controls show positive PASS, timeout TIMEOUT, and aggregate OOM OOM; the aggregate OOM control intentionally recorded orphan_after_parent=true while the cgroup was emptied.
* Build used a 120-second command timeout and RSS measurement; the 2-GiB cgroup limit was not applied to the build step. The tested consumer used V 0.5.2 (7647ce1) on Ubuntu 24.04 x86_64, imported source through an isolated module path, and excluded _test.v files. This was not a v.mod package-manager installation test.

### Contract boundaries and durable archive

The external consumer used big_from_i64 for the 31 signed corpus inputs. The result does not establish arbitrary decimal parsing or support for all possible BigInt representations. Raw malformed BigInt structs are outside the demonstrated contract; require_discrete_integer is a no-op and no recoverable-error guarantee is claimed for invalid inputs. The 31 input pairs are a finite sample, not a continuous-domain guarantee or production SLA. No Windows/macOS coverage is claimed.

Both exact ZIPs and this manifest were archived in the private project evidence folder /Project_Evidence/PC-BRANCH-V-AMHARIC/:

* post55-bounded-numeric-oracle_15301562090.zip — 26,127 bytes; SHA-256 eea40dca82d0fb900e04860b12f953aa3126166ebc92f822872dc5b19e2af854.
* post55-bounded-full-five-field-candidate_15433836287.zip — 33,087 bytes; SHA-256 95115ab5eedf66baf9957f564f540625e3e6084116b4dccdcc0d3646648671b7.
* POST55_ARTIFACT_ARCHIVE_20261202.txt records run/artifact IDs, expiries, sizes, hashes, control results, and scope limitations.

Both ZIPs were independently hashed before upload and materialized again from Library after upload; both readbacks are byte-identical to the verified source archives. No test or workflow was rerun for archival. v.mod remains version 0.0.1-stage01 with license field UNLICENSED; LICENSE remains unchanged and no SPDX/license-policy choice is asserted. No handoff package was prepared; release authorization remains NO. No Stage56, main update, merge, tag, release, Windows claim, or production algorithm change is implied by this addendum.


## Metric terminology correction — 2026-12-04

The 471,552,000-byte value for candidate case 16 is the cgroup-v2 `memory.peak` value, not per-process RSS. The earlier `peak RSS` label was inaccurate. This correction changes documentation only; it does not change the frozen corpus, expected outputs, candidate result, ZIP bytes, or archived manifest.

## Superseding Expansion B evidence addendum — 2026-12-04

This addendum supersedes the 2026-12-02 current-status block for the expanded Post55 scope. It preserves the original 31-case evidence and all earlier historical snapshots. It does not alter the production source, either frozen corpus, the oracle source, candidate workflows, historical acceptance gates, version metadata, or license metadata.

### Exact source, frozen inputs, and artifacts

* Live branch: `V+አማርኛ`; validated pre-documentation HEAD `e3cb18fae28629f6ed4c191202e362c3836990f5`, tree `540e75cf58e5bccaf3f8f398eab0ae2b93b5e75f`; its parent is `30f9b5291e53408c4be94cee63d2efbcd358d2d8`.
* Expansion B corpus commit: `80e7ffd3fdadd9d2b2f9e44dd797fa272a86d498`; exact corpus blob `b63ddcca2d500b65a45618790fb954ba0a76b26b`. It contains 24 disjoint, ordered pairs B01–B24. The original 31-pair corpus and its expected outputs remain unchanged.
* The approved catalog source used for mapping is `docs/SOURCE_LANGUAGE_CATALOG.md`, owner-approved documentation commit `3dac90a39dd99b0a2f950351c0bd40ec21b8f213`, blob `889e89aaf273a3cd43a50366314cffe061444202`. The mapping was prepared from this pinned documentation before building/running the candidate; candidate lookup helpers were not used as the source of expected names.
* Numeric freeze: run `47360565768`, job `145136629318`, artifact `15854211324`; ZIP 34,248 bytes, SHA-256 `144f6287c7295497d723a0eb332b99448131615be3bbab4ec0f8d7c49395d2ea`, CRC 108/108. The independent numeric expected JSON SHA-256 is `ce26337e37882a2c5b5a800172d6866cd0a606ea550dfe300ffdf0a54511d1f0`.
* Candidate: run `47382834832`, job `145215215204`, attempt 1, SUCCESS; its actual job log was read. Candidate artifact `15868761484` is 40,202 bytes, SHA-256 `121edb2aa839d787769e2b60fc5fafb594ad3ca8849ea5930693be401e37b83e`, CRC 113/113. The mapped expected JSON SHA-256 is `5a494176db692766069504158e6aec8b37c1a0715676994ebb2f7b04fb1fd039`.
* Both exact ZIPs were independently re-materialized from the private Library after upload and rechecked byte-for-byte, by SHA-256 and CRC. Private Library entries:
  * `/PC-BRANCH-V-AMHARIC-post55-expansion-b-numeric-15854211324.zip`, Library ID `libfile_f0868f8835788191a7f727e341709992`.
  * `/PC-BRANCH-V-AMHARIC-post55-expansion-b-candidate-15868761484.zip`, Library ID `libfile_6a11bf970aa481918e3b1083a4b5d640`.

### Independent five-field comparison

The candidate workflow verified the pinned numeric archive/hash and numeric expected file, then prepared the catalog mapping from the approved documentation before the V build. It ran B01–B24 sequentially. All 24 cases exited 0; all 120 ordered output fields matched exactly as UTF-8 against the independently mapped freeze and were cross-checked against raw stdout, comparison JSON, and summary. No case was retried. Every real case ended with cgroup populated=0, no orphan, zero memory-event deltas, and empty stderr. Original Post55 remains 31/31 cases and 155/155 fields; combined evidence is 55/55 distinct ordered pairs and 275/275 exact fields. This is finite sampled evidence only.

The automatic full regression run on the candidate HEAD was `47382834458`; jobs `145215213562` and `145215214183` reported SUCCESS and step summaries 81/81 and 5/5. This is metadata/step-summary verification only: those full-run logs were not reread for this adjudication. No candidate rerun or manual dispatch occurred.

### Resource controls and empirical margins

* Each candidate case used a fresh process, sequential execution, no retry, stop-on-first-failure behavior, a 120-second watchdog, and a cgroup-v2 process-group limit of `memory.max=2147483648`, `memory.swap.max=0`, `memory.oom.group=1`.
* Expansion B maximum case time: B22, 88.064 seconds; empirical margin to 120 seconds: 31.936 seconds.
* Expansion B maximum cgroup-v2 `memory.peak`: B04, 480,325,632 bytes; margin to 2,147,483,648 bytes: 1,667,158,016 bytes. This is a cgroup memory peak, not per-process RSS.
* Across the combined 55-case sample, maximum observed case time remains 115.166 seconds (original case 27; 4.834-second margin). Maximum observed cgroup-v2 `memory.peak` is 480,325,632 bytes (Expansion B case B04; 1,667,158,016-byte margin).
* Controls: positive PASS; timeout control 3.002 seconds and exit -9; aggregate OOM control exit -9, cgroup peak 2 GiB, `oom_kill=4`, `oom_group_kill=1`, populated=0. The OOM control recorded `orphan_after_parent=true`; this did not occur in any real candidate case.
* The candidate build took 0.20 seconds and measured 98,924 KiB RSS. The 2-GiB per-case cgroup limit was not applied to the build step; the build had its separate 120-second command timeout and RSS measurement.

### Demonstrated input and platform scope — not a universal support claim

The external consumer was built and run on Ubuntu 24.04 x86_64 with pinned V 0.5.2 (`7647ce1`). It imported source files into a clean unrelated module using an explicit module search path and excluded `*_test.v`; this was not a `v.mod` package-manager installation test. Both API input values were constructed with `big_from_i64` from the signed-i64 corpus values, yielding canonical BigInt inputs. The evidence does not establish arbitrary decimal-string parsing, all possible BigInt representations, raw malformed BigInt structs, or a recoverable-error guarantee for invalid inputs.

For the combined sample, the corpus-generation envelope is `|A-F| <= 125000` and `|T-A| <= 125000`. This describes the sampling envelope, not exhaustive testing of every pair in the rectangle and not a continuous supported-domain guarantee. No production SLA is established. No Windows or macOS validation is claimed.

Stage29 remains PASS; Stage30–55 remain ACCEPTED at their original scope. Expansion B is a Post55 bounded validation addendum, not Stage56. No production algorithm/API change, source/corpus/workflow change, version or license change, main update, merge, tag, release, handoff package, or Windows claim is authorized or implied.

