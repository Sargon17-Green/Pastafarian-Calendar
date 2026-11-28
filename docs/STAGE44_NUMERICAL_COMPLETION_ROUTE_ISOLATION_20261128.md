# Stage44 numerical completion route isolation — 2026-11-28

Base f5fe9ac0b4ca8dd904b5838acfe10983a9d351d3; run 46183335525 completed/success, 19/19 jobs, actual adjudicator 141102399336 emitted completed predecessor recheck PASS (30 manifest fields) and fresh trust PASS (20 evidence fields). Prior ZIP adjudication preserved in commander journal E14. No rerun.

Source audit: existing Stage01 strict CURRENT_STAGE and canonical predecessor-map readers already fixed. Candidate entry validates route/trust/checkout/ancestry, but tests/Stage44.Tests.ps1 previously ended all four routes with research-only STAGE44_PREFLIGHT and STAGE44_ACTIVATION=NOT_ACTIVATED. This is a static, demonstrated output-label defect, not a new Native failure. Reusable workflow remains frozen-only; canonical verify deliberately refuses activated candidate routes.

Fix: after unchanged 5027/0 count gate, emit exact research labels only for RESEARCH_PREFLIGHT. The three authorized candidate routes instead emit explicit candidate phase, bounded numerical result and acceptance NOT_CLAIMED. Unknown/case-variant/whitespace routes throw with no output. Eight new synthetic output-label cases use independent literal expected strings; existing assertion budgets unchanged. No metadata, numerical algorithm, oracle, workflow, evidence-adjudicator or lifecycle changes. New exact-SHA Native CI required; no candidate route is enabled by this patch.

NEXT: verify new automatic CI and eight label cases. Design dedicated candidate workflow and phase-specific externally adjudicated NATIVE/SEAL evidence acquisition (not candidate-derived); preserve frozen research workflow and fail-closed verify until complete. No activation, main, merge, release.
