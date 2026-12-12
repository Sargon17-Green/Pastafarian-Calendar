# Stage56 GMP real-year benchmark — bootstrap attempt record (2026-12-12)

PROJECT_ID: PC-BRANCH-PHP-MALAY  
Approved campaign contract: docs/STAGE56_GMP_ROW_REAL_YEAR_BENCHMARK_PLAN_20261212.md  
Trigger SHA: c4afe57ce904d24dcc3b8a2062c43172bd2fdbe4  
GitHub Actions run: 48902830677  
Provenance job: 150397981867  
Result: **WORKFLOW_BOOTSTRAP_FAILURE — NO PROVENANCE OR BENCHMARK EXECUTED**

## Observed failure

The push created run 48902830677 for workflow PHP Malay Stage56 GMP real-year paired benchmark. The provenance job failed in its first step, “Checkout PHP QA source at triggering SHA”.

The workflow file contained a literal backslash immediately before the GitHub Actions expression for the triggering SHA because the authored template preserved the escape character. GitHub therefore received the invalid ref "\c4afe57ce904d24dcc3b8a2062c43172bd2fdbe4" and reported that no branch or tag with that name existed.

The provenance artifact upload also rejected the artifact name because it contained the same literal backslash. This is a second manifestation of the same workflow-template escaping defect.

## Scope actually reached

- PHP QA source checkout: FAILED.
- Canonical external repository checkout: SKIPPED.
- Python/Node setup: SKIPPED.
- External reference export: SKIPPED.
- Python samples and 27-gate witness: SKIPPED.
- Scroll gate verification and semantic differential: SKIPPED.
- Benchmark job: SKIPPED because provenance did not succeed.
- PHP benchmark processes executed: **0 of 18**.
- Year data JSON generated: none.
- Benchmark artifact: none.
- No timing, memory, count/rank/unrank or semantic result exists for this attempt.

The companion Canonical Names Lock run 48902830548 completed successfully; it is unrelated to benchmark provenance.

## Workflow correction prepared

The workflow expressions are corrected to contain no literal backslash. The push trigger is narrowed to one dedicated file, tools/stage56_gmp_qa/REAL_YEAR_BENCHMARK_TRIGGER.txt, so documentation or workflow maintenance commits cannot accidentally launch another campaign. That trigger file is intentionally not created in this correction commit.

No benchmark process is automatically retried. A new explicit owner decision is required before creating the one-shot trigger file and launching the corrected campaign.

## Evidence links

- Failed workflow run: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48902830677
- Trigger commit: https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/c4afe57ce904d24dcc3b8a2062c43172bd2fdbe4

Stage56 remains NOT_ACCEPTED. The earlier synthetic GMP QA PASS remains valid only for its synthetic scope. No PHP production provider provenance is established.


## Second workflow attempt — provenance source-manifest quoting failure (2026-12-12)

Run 48903939129, trigger SHA fc40c7ef12893bb05cc761e2828a330cadab156a, provenance job 150401832823.

### Progress

- Checkout of the PHP QA repository at the trigger SHA: PASS.
- Checkout of the exact external canonical repository at cc2cf0b422757a5e7c33218ce30cffa8f99c6786: PASS.
- Python 3.12.16 setup: PASS.
- Node 22.16.0 setup: PASS.
- Canonical origin, HEAD, clean worktree, and three Git blob identity commands completed before the failing command.
- Source SHA-256 manifest step: FAIL.
- External reference export, Python samples, gate witness, Scroll verification and semantic differential: SKIPPED.
- Benchmark job: SKIPPED.
- PHP benchmark processes: 0/18.
- No year JSON export or benchmark artifact.

### Confirmed cause

The source manifest command passed the Unicode path canonical-source/sources/מגילת העיתים.md to sha256sum without shell quoting. Bash split the filename at the space, so sha256sum reported two nonexistent paths (canonical-source/sources/מגילת and העיתים.md) and exited 1.

The provenance artifact was nevertheless retained:
- Artifact ID: 16584674395.
- Name: stage56-gmp-real-year-provenance-fc40c7ef12893bb05cc761e2828a330cadab156a.
- Size: 3,193 bytes.
- ZIP SHA-256: a9ae3f627eb958edd73cacf21f2741aab7e192f8ef65b0ab797057c3fb198129.

### Correction prepared

The Unicode path is now passed as one quoted shell argument to sha256sum --. No trigger file was changed in the correction commit, so it cannot start another campaign. No automatic retry was made.

The one owner-approved campaign attempt has ended before provenance completion. A new explicit owner decision is required before modifying the one-shot trigger file to start another attempt.

Evidence:
- Run: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48903939129
- Trigger commit: https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/fc40c7ef12893bb05cc761e2828a330cadab156a
- Corrected workflow commit: https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/4e8b3a419bb4fe11da9811d8203f62815301767a

Stage56 remains NOT_ACCEPTED. No PHP benchmark process has run.

## Preventive provenance hardening before the authorized retry

A code review identified that the external exporter and Python semantic-sample script load the pinned core.py through importlib. Python may otherwise create an untracked __pycache__ entry inside the canonical checkout, while the subsequent gate-witness script requires that checkout to remain clean. The provenance shell step now exports PYTHONDONTWRITEBYTECODE=1 before invoking all three Python tools. This is preventive hardening, not the observed cause of run 48903939129; that run failed earlier at the unquoted Unicode filename. The trigger file remains unchanged until the authorized retry commit.
