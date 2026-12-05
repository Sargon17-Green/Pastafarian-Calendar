# B10 — Whole-stage adjudication after B03 and B06 updates

Date: 2026-12-05  
Project: PC-BRANCH-WAT-SPANISH  
Branch: WAT+Español  
Adjudicated live baseline: 70d22f5de7f77188ecd45ce5955c2c1e985675f4  
Previous adjudication: artifacts/stage02-b10-whole-stage-adjudication-20261205.md

## 1. Updated evidence set

This is a documentary re-adjudication. It does not rerun previously accepted tests and does not infer a whole-stage PASS from scoped results.

### B02 — internal integer representation

PASS within the documented internal integer-representation scope. It is not a calendar calculation, production-entrypoint, or whole-stage PASS. Preserve the existing B02 report and source-lock evidence.

### B03 — traversal and normative comparison

The prior 0/28 mismatch is now resolved within a bounded, temporary QA-copy test.

Original-WAT baseline:
- Run 47384595251; job 145221461629; tested SHA 4f98c7a3c26c5531d0d35fb4fc83746fbac152fe; completed SUCCESS.
- Artifact 15868455018; 17,452 bytes; SHA-256 7e5b7e83258fc1cc196639a925457f776050fe7be35c726f8689fdfea33ab849; CRC 11/11.
- The first 28 records (years 5000..4973) were independently compared against the pinned Scroll oracle: 0/28 matched. First divergence: year 5000, original WAT [-5, 6, -15058333, -15053411] versus oracle [-4, 4, -15057703, -15053459] for [open_index, close_index, open_day, close_day].

Corrected temporary-copy test:
- Run 47515886610; verify job 145661214322 SUCCESS; B03 job 145661214585 SUCCESS.
- Tested SHA 73cb94937d57b975cf7f2ea1847b812d141d8d2a.
- Artifact 15931470664; 188,766 bytes; SHA-256 6063a8ba5fcf23ff6641e73337d99777efbc6410432dd94a3b1458d952efff0e; ZIP CRC 13/13.
- Original normative WAT blob 70267bb5730678f81d6138a2224d6b8d9a193eb8 and raw SHA-256 0947ed11e8c4245ee367ebb659780bfb2e297c9dd950e018ed875f11382eda1f remained unchanged.
- Temporary WAT SHA-256 a13b5da9110c0b4b741de036c9e77228f3f1675bf32e134c1cb150a6be466f02; temporary WASM SHA-256 a5ecfd34ffb6fbac9e0691f4afdb1d0afec69800c489d83b401baf07b1e5a9db.
- Native exit 0 in 36.065612 seconds; 300-second watchdog; peak sampled RSS 53,592,064 bytes against a monitored 1-GiB ceiling; no timeout or ceiling exceedance.
- Independent oracle source commit 73a3ff88d34133a002f9bf6151fcdf3452b7b777, blob 291353f4e5a83bb3d958b7f98e32040ee00b9f8a.
- Result: 28/28 years 5000..4973 matched exactly in all five year-record fields; zero mismatches. Continuity, interval boundaries, and source immutability passed. Four ordered input probes, six initial bowls, six final sauce bowls, order46 six, eight selector probes, signed-year checks and three forward probes passed.
- The isolated cause was the r_add_small scratch alias: its TMP1 write overwrote the TMP1 input supplied by initial_bowls at line 464. The temporary QA copy used TMP8 at address 4672. This is a scoped QA result, not a production WAT modification or full Stage02 acceptance.

B03 disposition: PASS for the documented host-isolation/traversal and 28-year temporary alias-safe differential scopes. The original-WAT mismatch is explained and corrected in the temporary QA copy; no production-source change is implied.

### B04 — selector boundaries

PASS within the previously documented focused selector-boundary scope. No new run was required.

### B05 — directional year boundaries

PASS within the previously documented anchor and directional-boundary scope. The forward seal-11 and backward seal-12 rules remain directional; no inverse law is asserted.

### B06 — public five-field/full-weave differential

The V2 QA-only candidate now has a completed Native PASS:
- Run 47507968715; verify job 145636490297 SUCCESS; Native job 145636490623 SUCCESS.
- Tested SHA 94841c5b892075b8fd51e4a7fc12df07b0819c75.
- Artifact 15926973802; 206,893 bytes; SHA-256 4842276665aaae05a18fea0375994370eefec239a86f4d651e79fba33877bc9a; ZIP integrity PASS.
- Five fresh instances/cases: all five public fields and full independent weave comparisons PASS; 94,992 weave bytes; guards 5/5; maximum year length 5,778; historical closing+1/year-5001 witness retested separately.
- Native exit 0 in 21.819527 seconds; sampled peak RSS 298,610,688 bytes. Candidate WASM SHA-256 c797f3ce5b6d7af7b772daa2a9ff4ee0ee2d835f0788906f98fb2f5b35153b82.

B06 disposition: PASS for the documented V2 temporary-candidate five-public-field/full-weave scope. It is not production integration and does not erase the candidate boundary.

### B07 — synthetic failure matrix

PASS within the isolated failure-matrix harness scope: 10/10 cases across the five documented failure classes. It does not establish a production error ABI.

### B08 — production-entrypoint inventory

PASS as a static inventory only: three src modules, 36 exports, zero imports, no production calendar entrypoint. The approved Alternative B keeps the bootstrap neutral and treats production integration separately. That separate integration has not been implemented or authorized by this adjudication.

### B09 — historical provenance

The owner-approved reconstructed bundle is verified as RECONSTRUCTED_NOT_ORIGINAL. Its ZIP SHA-256 is 389f9be2c8ec6cc0c2f4b95f877409c9817a2acac3764b00abfbbd86bda8ef20; manifest SHA-256 is d4f1c79a2f40e85e7756dc217cadda5c409aa264b8df8767e9773f3f18aa5fca. The original historical Stage02 ZIP and contemporaneous manifest remain absent. No retrospective equivalence claim is made.

## 2. Whole-stage decision

B10 remains ADJUDICATED_NOT_ACCEPTED. Stage02 remains NOT_ACCEPTED; Stage03 remains NOT_OPENED.

The updated B03 and B06 scoped PASS results remove the previous B03 0/28 and B06 V2 five-field gaps from the evidence matrix. They do not close the remaining whole-stage conditions:

1. B08: no production calendar entrypoint exists in src. Alternative B intentionally keeps the bootstrap neutral; a separate production-integration workstream requires explicit owner authorization.
2. B09: the historical original ZIP and contemporaneous manifest remain unrecovered. The reconstructed package is verified but is not the historical original; using it as a substitute for the historical provenance gate requires an explicit owner decision.
3. DEVELOPMENT_STAGE.md continues to record CURRENT_STAGE=1 and LAST_COMPLETED_STAGE=1. No stage-marker update or Stage03 opening is justified by these scoped QA results.

## 3. Required owner decisions / next action

Before whole-stage acceptance can be reconsidered, the owner must decide:

1. Whether to authorize a separate production calendar-entrypoint integration while retaining the neutral bootstrap (Alternative B), or keep production integration out of scope.
2. Whether to accept the verified RECONSTRUCTED_NOT_ORIGINAL B09 package as an explicitly nonhistorical substitute for the missing historical ZIP/manifest for the Stage02 provenance decision, or require the original files.

Until those decisions and the corresponding gates are resolved: Stage02 NOT_ACCEPTED; Stage03 NOT_OPENED. No production integration, stage-marker update, main, merge, or release is performed by this report.
