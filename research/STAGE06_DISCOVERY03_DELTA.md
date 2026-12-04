# Stage 6 DISCOVERY03 — implementation delta

This is the isolated Stage 6 delta, separate from the historical contract.

Added:
- src/LegacyDistance.chpl: arbitrary-precision absolute difference between two Patch02 day tags.
- test/stage06_discovery03_tests.chpl: real-route regression, route/metric isolation, 42 directed cases, expected-red marker.
- test/stage06_discovery03_audit.py: independent Python integer oracle and reversal audit.
- test/run_stage06_tests.sh: bounded Chapel compile/run, exact expected-exit verification, source and canonical-name evidence, manifest.

Changed:
- src/MonsterBootstrap.chpl: new Stage 6 phase/status, context outputs, dispatcher, and makeDiscovery03Context. The new route uses two separately validated Patch02 contexts.
- .github/workflows/canonical-names-lock.yml: exact-head Stage 6 expected-red Native gate and evidence artifact; documentation-only commits are excluded from this Native workflow.
- DEVELOPMENT_STAGE.md: records Stage 6 in progress, Stage 5 still the last completed stage, and EXPECTED_RED as the intended repository state.

Preserved:
- LegacyDayTag, Patch02Adapter, all Stage 1–5 test files and runners, NormativeOracle, canonical names lock contents, and all previous route semantics.
- No Patch03 code or chronological correction.
- No main, merge, release, or publication.

Architecture constraint:
- Production validates only predecessor status/phase. It does not read branchTrace or metrics for routing.
- Stage 6 tests inspect calculation and target Patch02 traces/metrics independently as observational evidence.
