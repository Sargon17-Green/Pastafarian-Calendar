# QA31DG — Source-bound Stage1 coverage and gap reconciliation

Project: PC-BRANCH-BEFUNGE98-KYRGYZ. Date: 2026-12-05.
Review baseline HEAD: 691c6395978108598090456fdff0b96bef2e2a1f (branch identical, ahead=0, behind=0).
Active source A: src/work_counts.b98, Git blob 7418e1ec5fe88fe5c14b75710dea2d5607527f28; previously verified SHA256 a59c1066843abfde9b059e9ec62b2c9daf0483f116095bbd78c19cf28ab59137.
Compatibility source L: src/interleaved_work_counts.b98, blob 560d6aa5807a7f766213a33835cce85eab0fa40c.
Neither source, reference, runtime nor acceptance criteria changed.

## Evidence rules

A finite observed trajectory is not universal reachability, and output parity is not causal necessity. A legacy source pin cannot be promoted to active-source evidence. A checkout pin alone does not establish which source a harness actually runs. A job whose log does not identify its executed source is classified conservatively as unresolved for active-source coverage, not failed. API metadata is not independent archive hashing. No accepted trace or reference replay is repeated.

The governing DEVELOPMENT_STAGE.md at this HEAD (blob dee8c57d9270266004b79f4155c0bd09b3e2bf03) retains CURRENT_STAGE=1, LAST_COMPLETED_STAGE=0, FULL_FUNCTIONAL_QA_PASS=NO and GEOMETRIC_SPAGHETTI_QA_PASS=NO. The QA31DF contract (blob b0d6c6f6363284b4994808d686feadb5a567c194) explicitly limits acceptance to its finite frontier.

## Reconciliation of existing active-source evidence

| Gate | Exact evidence | Finding and residual gap |
|---|---|---|
| Last decimal iteration and numeric state ownership | QA31DA commit aa2bd5db5cc1c24498cda9a38cea1d9eafea4b40; QA31CZ run 47394513618 artifact 15872282615; four traces, 160220 steps; 43680 algebraic checks | Conditional general last-iteration algebra for valid nonzero input plus finite physical owner evidence for nine cells. Zero-loop, invalid and end-to-end causal coverage not inferred. |
| Physical p/g ownership | QA31DB archive SHA256 52927196fdcbadcf33a1f02c22b267cd07cfc0c4990b3f871c28c30c58dbe6f8; prior verified four traces | 56/58 static p and 94/98 g sites seen; 41 write targets classified; 15 multiwriter and 25 multireader data cells. Observed last-writer consistency is not all-input ownership. |
| Unobserved alternate buffer route | QA31DC archive SHA256 cd8d67f46b67f0efb793d8d90792fd9bc08ece4395066864a1373399f27bbc78 | Static decode of g(57,32), g(57,35), g(127,35), p(152,35), g(199,35), p(248,35); not a proof of deadness. |
| EOF/LF dispatch | QA31DD run 47505340793/job145628235921/artifact15925764543, SHA256 a368fff5c1d7bde7db5d9f9ccf860223cebe5649cc425fe90c181f7ce3dda3e2 | Prior verified 3 active traces 52282 steps: EOF route reaches row32/35 and writes 12345 to (11,49), LF bypasses it, complete four-field control matches seven outputs. Do not infer global all-input ownership or union site coverage without exact trace union. |
| Active geometry capture | QA31DE run47506794346/artifact15926868795 SHA256 491f24802cf9bae0280ff334248ffb668b8d1e286742dd745b2edc46c0f1b6a6 | Eight valid traces reused by DF, plus distinct invalid-sign-3 trace retained outside roster. |
| Finite active geometry | QA31DF run47528788238/job145701142685/artifact15936651069 SHA256 2fac07276e004de59c00a2453b456eb06994158873dafb0ab53259dfb0ebdf73 | 17 cases (14 valid,3 invalid), 685789 physical rows, 9 forks,8 joins,3 dual,17 cases with within-run dual,11 fingerprints; 13 thresholds true; nine previously new and eight reused traces; 42 reused independent reference outputs. Current audit-only job completed/success 12/12 steps and metadata digest matches the prior independently downloaded archive. No new candidate/reference runs. Finite gate accepted, full gates OPEN. |
| Broad functional regression | run47420387943 job145347057643 and job145347057847 | Exact active source is pinned in workflow; explicit active invocation in fused-workcounts and invalid loops; reset log names 13 active-source executions plus 3 archived baseline executions. 421 overall targeted invocations are NOT 421 active-source invocations. Full functional coverage remains open. |
| Deeper arithmetic causal dependency, SCC read-after-write, u-to-x mediation and opcode necessity | Regression jobs below | Legacy-source intervention evidence remains valid only for its pinned legacy candidate. Active QA31CP signed digit-gate and DA/DB/DD/DF evidence are distinct and do not substitute for deeper active-source intervention and rescue proofs. |
| Native concurrent IP and fingerprints | New static inventory below | No literal parentheses or t on active static grid; runtime configured with disabled fingerprints and no concurrency in existing traces. No active Native capability/causality claim. |
| Overall Stage1 | DEVELOPMENT_STAGE and QA31DF contract | NOT_ACCEPTED; 0/55; no Stage2 or merge. |

## Regression run 47420387943 — all 30 actual job logs reviewed

Run metadata: artifact15886606929 identifies exact run head aa2bd5db5cc1c24498cda9a38cea1d9eafea4b40. 30/30 jobs completed/success, 69 artifacts listed. For this reconciliation all job logs were read; the representative geometry artifact metadata matches the prior verified digest. No new ZIP downloads or rehash claims. Workflow at review HEAD blob 7b89dcf12160c507ba749ae5d7da658333cd4695.

A = direct active source execution established, L = legacy source explicitly used or pinned for the stated candidate test, C = candidate/capability only, U = active source identity not established by examined log; mixed jobs not generalized from one subtest. A legacy pin alone is not proof that every subtest uses L.

| Job ID | Job | Evidence marker and scope |
|---|---|---|
|145347057643|native-regression|A mixed; 421 overall targeted Native invocations; workflow pins A and L, explicitly runs A fused workcounts.|
|145347057121|native-write-audit|L; actual candidate path L; write audit, posthandoff parity, geometry; GEOMETRIC_SPAGHETTI_QA_PASS=NO.|
|145347057793|native-diverse-production-geometry|L; 17 cases, 8 forks/7 joins/3 dual, 11 fingerprints, 1988 SCC reads; geometry NO.|
|145347057448|native-arithmetic-scc-pg-read-causality|L; 3/3 and ten falsified reports rejected.|
|145347057905|native-executed-spaghetti-operator-causality|L; w/braces 3 each, u=0; twelve falsified reports rejected.|
|145347057725|native-real-u-three-payload-slots-causality|L; 3 final changes, 9 immediate; ten forgeries rejected.|
|145347057735|native-real-u-reverse-count-causality|L; six vector/stack changes, no normal changed-output completion; 11 forgeries rejected.|
|145347057775|native-real-u-stack-transfer-operand-causality|L; 6 immediate state and route changes; 12 falsifications rejected.|
|145347057953|native-expanded-six-valid-u-to-x-stack-causality|L; 12 two-channel rescues, zero direction-only rescues; 13 forgeries rejected.|
|145347058088|native-real-u-to-x-vector-mediation|L; six full-stack rescues, zero direction-only; 13 forgeries rejected.|
|145347057489|native-executable-gate-counterfactual|L; two bounded dependence and two sham controls.|
|145347057847|native-exact-program-object-reset|A mixed; 13 explicit A +3 archived cases in 16 runs; all-retired-spaces 31/93/45807.|
|145347056854|native-same-interpreter-isolation|U; 24 sequential and two overlapping distinct Program pairs. Not evidence of t in A.|
|145347058500|native-live-pair-interleaving|U; 29 hostile reports rejected. Distinct Program isolation is not native multi-IP t.|
|145347057961|native-same-program-fault-recovery|L pinned; nine fault reset/recovery injections, active-specific scope not established.|
|145347058467|native-injected-peer-failure-isolation|L pinned; 12 negative reports. No A t claim.|
|145347057281|native-lexical-contract|U; nine rejection cases, legacy negative control reproduced.|
|145347057312|native-lexical-parser-candidate|C; 43 valid,48 invalid parser candidate.|
|145347058111|native-integrated-lexical-candidate|C; 19 valid,6 numeric,15 lexical rejections,123 executions.|
|145347057819|native-two-field-scanner-differential|Other entrypoints; 27 suffix comparisons,39 rejections,15 historical RED.|
|145347057879|native-spaghetti-opcode-capabilities|C; ten test-only probes; geometry NO.|
|145347057898|native-kplus-2d-arithmetic-candidate|C/L pinned; five test-only and 17 differential cases, geometry NO.|
|145347058466|native-advanced-turn-jump-candidate|C/L pinned; 17 test cases, geometry NO.|
|145347057934|native-stage1-structural-corpus|L pinned; other structural/year5000 tests also present; Stage1 OPEN.|
|145347057814|native-structural-reference-properties|U/other reference domains; 125 invocations.|
|145347057543|native-adversarial-rank-domains|U/other rank domains; 182 invocations.|
|145347057417|native-stage1-year5000-irregular (ceiling)|Other reference domain; 57 cases +14 hostile controls.|
|145347057443|native-stage1-year5000-irregular (cross)|Other reference domain; 81 cases +14 hostile controls.|
|145347057632|native-stage1-year5000-irregular (floor)|Other reference domain; 81 cases +14 hostile controls.|
|145347057422|native-sauce-choice-composition|Other/uncertain active scope; 7 pairs,95 invocations; FULL_FUNCTIONAL_QA_PASS=NO.|

## New targeted read-only static gate actually executed

Fetched complete UTF-8 active file directly at review commit, returned exact blob 7418e1ec5fe88fe5c14b75710dea2d5607527f28. Scanned every character of its 1837194-character content, split at LF into 2016 rows, maximum row length 1531. Counted zero literal '(' cells, zero ')' cells and zero 't' cells; 58 p, 98 g (matches independent previous QA31DB static inventory). Coordinates are zero-based, character count includes nonexecuted cells; no trimming, path filtering or execution semantics inferred. This establishes static absence, NOT dynamic impossibility: p, runtime overlays and generated opcode bytes require separate analysis. Existing trace runtime disables fingerprints/concurrency. No reason to dispatch a Native test solely to exercise nonexistent literal operators. No waiver or assumption that a requirement is optional.

## Next justified targeted gate — source-bound offline causal prerequisite

First consume the already archived QA31DF 17 traces and QA31DD three traces (no Native/reference replay). Require exact source blob, prior SHA256/manifest pins, typed receipts, trace continuity and source coordinates. Independently derive the union of executed p/g sites, and for each executed p replay actual destination and old/new values; flag all executable-cell writes of integer 40,41,116 (ASCII (,),t), including any later fetch or replacement. Distinguish literal source, dynamic byte, actual execution, and unsupported interpreter mode. Do not equate absence within the finite corpus with universal absence. Independently reconstruct last-writer -> g reader -> next executable gate edges from the active traces where stack/state evidence is sufficient; record unknown if missing. Hostile tests must reject swapped source blob, detached trace, changed writer coordinate/value, fabricated future read and forged opcode execution. Report exact coverage denominator and residual unknowns. Bound offline analysis to one CPU, 1 GiB, 128 PIDs, no network in execution, and explicit watchdog; archive manifest and exit status. No new Native/reference execution before a unique active-source causal intervention is justified from this map. A later intervention, if needed, must pair baseline, sham, targeted operand or read-value change, and rescue with independent seven-field oracle, same active blob, and no permanent source alteration. Do not claim PASS before execution and artifact review.

This document and the static inventory are QA-only evidence. No new Native run, no new CI dispatch, no production changes, no acceptance escalation.
