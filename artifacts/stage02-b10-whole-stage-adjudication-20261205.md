# B10 whole-stage adjudication — 2026-12-05

Project: `PC-BRANCH-WAT-SPANISH`  
Branch: `WAT+Español`  
Adjudicated baseline HEAD: `8ce1d1c400dcc54343ca0f652a3052aeb29d7201`  
Outcome: `ADJUDICATED_NOT_ACCEPTED`  
Stage02: `NOT_ACCEPTED`  
Stage03: `NOT_OPENED`

## 1. Adjudication contract

B10 is a documentary whole-stage decision over the existing B02–B09 evidence. Inputs are the exact-branch gate reports, their recorded run/job/log/artifact identities, the normative DISCOVERY01 contract, the current stage marker, and the owner-approved B09 reconstruction. Output is a gate matrix and a single whole-stage disposition.

Independent adjudication rule: no PASS is inferred from a queued/skipped job, a report summary alone where a more precise correction exists, a local JSON being described as CI, a QA-only candidate being described as production, or a reconstructed package being described as the historical original. Existing accepted evidence is not rerun. B10 is a review of recorded evidence, not a new Native test.

Boundaries: no production source or bootstrap changes; no stage-marker change; no Stage03; no main, merge, or release.

## 2. Gate matrix

| Gate | Recorded disposition | Scope and remaining limitation |
|---|---|---|
| B02 | PASS, internal integer representation only | The 2026-11-28 integer-oracle record covers signed representation and lexical candidates. It records zero calendar calculations, no Native execution, no differential execution, and `stage02_accepted=false`. |
| B03 | Partial/scoped PASS plus unresolved semantic evidence | Host-isolation QA passed in its own scope (the corrected run-46932041957 record identifies job 143645085221 as the successful host job; job 143645085175 was the callsite job and failed static Python compilation). Earlier full traversal run 46204871823 did not complete its 100-step batch; only 27 transitions completed before the 60-second timeout. The separate direct-source normative comparison reported 0/28 shared year records matching. Host isolation does not resolve that semantic mismatch. |
| B04 | PASS, focused selector-boundary scope | Existing focused oracle/Node differential/WasmKit evidence covers the specified boundary probes on its pinned selector source. It is not a full calendar or production-entrypoint acceptance. |
| B05 | PASS, anchor and directional year-boundary scope | Run 46932609030 / job 143645359032 reports the year-5000 anchor, directional transitions and six-point boundary witnesses. It is not a full five-public-field end-to-end acceptance. |
| B06 | Partial; small-weave and slots-only candidate evidence PASS, full public-field gate unresolved | The small-family Native weave and the later slots-only temporary candidate have bounded PASS results. The separate public five-field differential recorded an actual out-of-bounds trap at the closing+1 witness. The later structural diagnostic found measured closure/slot overlaps, but its full repaired run did not execute because the QA classifier asserted the wrong OOB string. The slots-only candidate pass does not erase the earlier public-field failure or prove production integration. |
| B07 | PASS, isolated failure-matrix harness only | Corrected manifest run 47434659539 / job 145396627922 reports ten controls across five failure classes. This validates the synthetic harness classification and no-date-on-failure behavior, not a production error ABI. |
| B08 | PASS, static production-entrypoint inventory only | Recheck run 47435469071 / job 145399391395 passed on checkout SHA 64c15eb6701e56ff5aea620e4e61aecdf83e9b23. Inventory: three `src/` modules, 36 exports, zero imports, no production calendar entrypoint. Alternative B intentionally keeps the bootstrap neutral; separate production integration has not occurred. |
| B09 | `RECONSTRUCTED_NOT_ORIGINAL` collection created and verified | New ZIP SHA-256 `389f9be2c8ec6cc0c2f4b95f877409c9817a2acac3764b00abfbbd86bda8ef20`; manifest SHA-256 `d4f1c79a2f40e85e7756dc217cadda5c409aa264b8df8767e9773f3f18aa5fca`. The original historical ZIP and contemporaneous manifest remain absent. The reconstruction is not retroactive original provenance. |

## 3. Whole-stage decision

B10 is adjudicated **NOT ACCEPTED**. The scoped PASS results above are valid only within their own contracts. They do not compose into Stage02 acceptance.

Decisive unresolved items:

1. The historical Stage02 ZIP and contemporaneous manifest were not recovered. B09 now has an owner-authorized, verified reconstruction, but the package is explicitly not original.
2. The full B03 traversal/normative evidence remains unresolved; the recorded traversal was incomplete and the independent comparison reported 0/28 matching shared year records.
3. The full B06 five-public-field differential remains unresolved after a real closing+1 out-of-bounds result. Later small-weave/slots-only candidate PASS evidence is not a substitute.
4. B08 confirms that the current `src/` tree has no production calendar entrypoint. The approved Alternative B preserves the neutral bootstrap and treats production integration separately; that integration is not present.
5. `DEVELOPMENT_STAGE.md` still records `CURRENT_STAGE=1`, `LAST_COMPLETED_STAGE=1`. No evidence authorizes changing the marker to Stage02 or opening Stage03.

Therefore: `B10=ADJUDICATED_NOT_ACCEPTED`; `Stage02=NOT_ACCEPTED`; `Stage03=NOT_OPENED`. This is a completed adjudication decision, not a PASS of the stage.

## 4. Next authorized technical action

Continue with B06's outstanding QA-only public five-field differential on a fresh temporary candidate. Derive expected values independently from the normative source, keep the original source and bootstrap immutable, preserve canonical prefix/descending-ID closure ordering and directional seal rules, and include the previously failing closing+1/year-5001 witness alongside the four boundary cases. Capture exact source/QA SHA, native outputs, all five fields, watchdog/resource evidence, artifact hashes and independent output hashes. Do not claim full B06 acceptance until every required case and the independent oracle pass.

B03's traversal/normative mismatch remains a separate unresolved item and must remain visible in the next adjudication. No production integration, stage-marker update, Stage03, main, merge, or release is authorized by this B10 record.
