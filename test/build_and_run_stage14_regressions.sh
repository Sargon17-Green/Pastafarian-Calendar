#!/usr/bin/env bash
set -uo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p evidence
LOG=evidence/stage14-regressions.log
: > "$LOG"
failures=0

echo "PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE" | tee -a "$LOG"
echo "SOURCE_SHA=$(git rev-parse HEAD)" | tee -a "$LOG"
echo "SOURCE_TREE=$(git rev-parse HEAD^{tree})" | tee -a "$LOG"
echo "FPC_VERSION=$(fpc -iV)" | tee -a "$LOG"
if [[ "$(fpc -iV)" != "3.2.2" ]]; then
  echo 'REGRESSION_FPC_VERSION=FAIL' | tee -a "$LOG"
  exit 1
fi

run_one() {
  local label="$1" script="$2" rc=0
  echo "BEGIN_$label=$(date -u +%Y-%m-%dT%H:%M:%SZ)" | tee -a "$LOG"
  bash "$script" > "evidence/$label.log" 2>&1 || rc=$?
  echo "REGRESSION_$label""_EXIT=$rc" | tee -a "$LOG"
  if [[ "$rc" -ne 0 ]]; then
    failures=$((failures + 1))
    echo "REGRESSION_$label""_TAIL_BEGIN" | tee -a "$LOG"
    tail -n 80 "evidence/$label.log" | tee -a "$LOG"
    echo "REGRESSION_$label""_TAIL_END" | tee -a "$LOG"
  fi
}

# Stage01/02/03 are run by their existing push workflows on this exact commit.
# These additional accepted-stage suites have no matching push trigger for the
# Stage14-only files, so execute their canonical bounded runners here.
run_one stage05 test/build_and_run_stage05_foundation_tag.sh
run_one stage07 test/build_and_run_stage07_distance.sh
run_one stage09 test/build_and_run_stage09_stone_snapshot.sh
run_one stage11 test/build_and_run_stage11_hidden_drop_order.sh
run_one stage12 test/build_and_run_stage12_prior_history.sh
run_one stage13 test/build_and_run_stage13_prior_history.sh

echo "REGRESSION_FAILURE_COUNT=$failures" | tee -a "$LOG"
if [[ "$failures" -ne 0 ]]; then
  exit 1
fi
echo 'REGRESSION_SUITE=PASS_ALL_SIX_ON_EXACT_SHA' | tee -a "$LOG"
