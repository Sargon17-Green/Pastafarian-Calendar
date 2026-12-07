# Stage38 / DISCOVERY19 — bounded boundary-envelope stress

## Why this stage exists

Stage37 established the production one-year locator and a 1,024-step guard. The largest tested distance was 28 years. Stage38 measures a wider envelope and derives an upper bound for every successful result whose selected year remains inside the current gate-index domain.

## Measurable contract

- Fixed calculation day (C=-15055671).
- Stress gate indices (K\in\{-768,0,768\}), each with target offsets (-1,0,+1): 9 cases.
- For every target, start at Year5000, explicitly walk only with NextYear/PreviousYear, and count transitions. Require production LocateYear to match that path in year number, opening/closing gate indices and days, candidate count, candidate array length, rank, question day and selector seal.
- Compare all results to the independent `TNormativeCalendar.LocateYear` and exact oracle gate cache.
- Test vectors must exceed 64 one-year transitions but remain within 128; Native runtime is bounded to 600 seconds and memory to 2 GiB.
- Verify the Year5000 anchor pair is gate indices (-4,4), the gate-index envelope is +/-4096, and each candidate year pair has a minimum six-gate separation.
- For a successful result within that envelope, the maximum boundary distance from the Year5000 anchor is (4096-4=4092) gate intervals in either direction. Thus the maximum one-year transitions are (lfloor4092/6ceil=660). Verify the production cap 1,024 is strictly greater than 682.
- Static source audit verifies MAX_GATE_INDEX=4096, MAX_YEAR_STEPS=1024, that the six-gate filter is actually used by CandidatoAnoLegacy, and that production LocateYear contains no 365-day estimate.

The 365-day estimate remains diagnostic telemetry only. This stage changes no production source. Stage38 is NOT_ACCEPTED until Native, independent oracle, source-bound proof and artifact verification pass. No main/merge/release.


## QA correction after exact Native failure

Run 47888214075/job 146870997247, artifact 16091550032 (SHA256 fc9d678164a872cd17d7fd0e5514568068ebd69ad4a0a14ce1b63689e0503101, CRC 6/6) compiled FPC 3.2.2 but exited 217 at the first anchor assertion; actual.tsv was empty. Verified Stage37 artifact 16089311675 (SHA256 21d9770ae691b1385d59cd01bfaefe72f4c7f6458c705d503bdbfe138dff49a0, CRC 8/8, manifest 7/7), cases 7–9, shows (-4,4) for C=FOUNDATION on the identical production blob. Correct the anchor and cross-check it against independent calendar oracle. For successful walks entirely in the gate envelope, n*6 <= 4092, hence n <= floor(4092/6)=682 <1024. This is not a success guarantee outside the domain. Also repair static verifier's whitespace-sensitive constant check and restrict function scanning to implementation. No production changes; Stage38 remains NOT_ACCEPTED until new Native evidence.
