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
