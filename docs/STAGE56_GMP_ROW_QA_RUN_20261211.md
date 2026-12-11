# Stage56 GMP row candidate — QA execution record (2026-12-11)

PROJECT_ID: PC-BRANCH-PHP-MALAY  
QA branch: qa/php-malay-stage56-production-candidate-20261210  
Run: 48880066335  
Job: 150318958882  
Test SHA: e6bb0df7ee071e6aabc8e044bdaa6682e20b38b2

## Scope and change

The owner authorized one targeted test bootstrap correction and one QA run. Exactly one line was added to tests/stage56_gmp_row_candidate.php:

require_once dirname(__DIR__) . '/src/Patches/MonthWeavingAdjoint56.php';

It appears before the existing require for MonthWeavingRanker56.php. The commit changed only this test file (+1/-0). No algorithm, recurrence, cache, production source, main, merge or release changes were made.

## Run result

**FAIL — test harness output was not valid JSON. Stage56 remains NOT_ACCEPTED.**

- GitHub Actions run 48880066335 completed with conclusion failure.
- PHP 8.3.37 installed; GMP extension enabled.
- PHP syntax checks: 4/4 passed (src/BigInt.php, MonthWeavingInterleaving56.php, MonthWeavingRanker56.php, stage56_gmp_row_candidate.php).
- Artifact upload succeeded.
- The Python oracle exited while parsing the PHP subprocess stdout at json.loads(line), line 130 of tools/stage56_gmp_qa/gmp_row_oracle.py. The captured Python traceback is in stderr.txt; stdout.txt is empty because the Python oracle prints its summary only after all checks pass.
- No rank/unrank comparisons, full DP row digest comparison, stress vectors, or maximum-bound checks can be claimed as passed by this run.

## Confirmed root cause

tests/stage56_gmp_row_candidate.php includes tests/stage56_weaving_frontier.php to reuse enumerate56(). The included file is not a quiet helper: it executes its own frontier checks at top level and emits a human-readable status line at line 102:

STAGE56_WEAVING_FRONTIER_B1 vectors=120 prefixes=18302 words=3940 rejected=6 status=PASS

That line is not JSON. The Python wrapper currently assumes every non-empty line from the PHP subprocess is a JSON record. Thus the include contaminates the JSON-lines protocol before the first candidate row record is parsed. This explains the JSONDecodeError without implying any GMP arithmetic mismatch.

## Evidence

- Commit: https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/e6bb0df7ee071e6aabc8e044bdaa6682e20b38b2
- Run: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48880066335
- Artifact: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48880066335/artifacts/16572031309
- Artifact ID: 16572031309; size 2,421 bytes; ZIP SHA-256 16036e57132de7668e93757d1378906a6164b0ecb44f556a266596e5fc3e7fd4; GitHub artifact digest matches; ZIP integrity check passed (10/10 files).
- Artifact contents confirm project ID PC-BRANCH-PHP-MALAY, exact test SHA, PHP 8.3.37, GMP enabled and all four lint outputs.
- The PHP frontier source was read at the same test SHA; its line 102 contains the status echo above.
- Canonical Names Lock companion run: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48878276690 (success).

## Next decision

A minimal, test-only correction is available: buffer output while requiring tests/stage56_weaving_frontier.php, then verify the captured output equals the expected frontier summary before continuing. This keeps the PHP subprocess stdout reserved for JSON Lines and does not change the GMP algorithm. Alternatively, stop without another run. A further run requires a new explicit owner decision. Stage56 remains NOT_ACCEPTED until all candidate checks and independent DP-cell oracle comparisons pass.
