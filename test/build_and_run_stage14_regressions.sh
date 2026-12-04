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
# Stage12's accepted seed belongs to its historical source SHA. Stage13 deliberately
# removed that seeded defect from production, so the Stage12 runner must not be
# applied to current code (it correctly exits 0 there). Re-run Stage12 at the
# exact accepted Stage12 SHA in an isolated detached worktree; run Stage13 below
# against this current Stage14 SHA.
run_stage12_historical() {
  local accepted_sha='eb72c74337940822b550d9d48e5908261c8555db'
  local accepted_tree='b64122b5d657812ff2ca3b58a5885cf3c69c1be6'
  local worktree="$PWD/build/stage12-accepted-source"
  local rc=0
  echo "BEGIN_stage12_historical=$(date -u +%Y-%m-%dT%H:%M:%SZ)" | tee -a "$LOG"
  mkdir -p evidence build
  if [[ -e "$worktree" ]]; then
    echo "STAGE12_HISTORICAL_WORKTREE_ALREADY_EXISTS=$worktree" | tee -a "$LOG"
    rc=1
  elif git fetch --no-tags --depth=1 origin "$accepted_sha" > evidence/stage12-fetch.log 2>&1; then
    if git worktree add --detach "$worktree" "$accepted_sha" >> evidence/stage12-fetch.log 2>&1; then
      local actual_sha actual_tree
      actual_sha="$(git -C "$worktree" rev-parse HEAD)"
      actual_tree="$(git -C "$worktree" rev-parse HEAD^{tree})"
      echo "STAGE12_HISTORICAL_SOURCE_SHA=$actual_sha" | tee -a "$LOG"
      echo "STAGE12_HISTORICAL_TREE_SHA=$actual_tree" | tee -a "$LOG"
      if [[ "$actual_sha" != "$accepted_sha" || "$actual_tree" != "$accepted_tree" ]]; then
        echo "STAGE12_HISTORICAL_CHECKOUT_MISMATCH=1" | tee -a "$LOG"
        rc=1
      else
        (cd "$worktree" && env -u GITHUB_SHA bash test/build_and_run_stage12_prior_history.sh) > evidence/stage12.log 2>&1 || rc=$?
      fi
      if [[ -d "$worktree/evidence/stage12" ]]; then
        mkdir -p evidence/stage12-historical
        cp -a "$worktree/evidence/stage12/." evidence/stage12-historical/ || rc=1
      else
        echo "STAGE12_HISTORICAL_EVIDENCE_MISSING=1" | tee -a "$LOG"
        rc=1
      fi
      if [[ -d "$worktree/build/stage12" ]]; then
        mkdir -p build/stage12-historical
        cp -a "$worktree/build/stage12/." build/stage12-historical/ || rc=1
      else
        echo "STAGE12_HISTORICAL_BUILD_OUTPUT_MISSING=1" | tee -a "$LOG"
        rc=1
      fi
      git worktree remove --force "$worktree" >> evidence/stage12-fetch.log 2>&1 || rc=1
    else
      rc=$?
    fi
  else
    rc=$?
  fi
  echo "STAGE12_HISTORICAL_ACCEPTED_SHA=$accepted_sha" | tee -a "$LOG"
  echo "REGRESSION_stage12_historical_EXIT=$rc" | tee -a "$LOG"
  if [[ "$rc" -ne 0 ]]; then
    failures=$((failures + 1))
    echo 'REGRESSION_stage12_historical_TAIL_BEGIN' | tee -a "$LOG"
    if [[ -f evidence/stage12.log ]]; then tail -n 80 evidence/stage12.log | tee -a "$LOG"; fi
    if [[ -f evidence/stage12-fetch.log ]]; then tail -n 40 evidence/stage12-fetch.log | tee -a "$LOG"; fi
    echo 'REGRESSION_stage12_historical_TAIL_END' | tee -a "$LOG"
  fi
}
run_stage12_historical
run_one stage13 test/build_and_run_stage13_prior_history.sh
run_one stage15 test/build_and_run_stage15_grind_zero_one.sh

echo "REGRESSION_FAILURE_COUNT=$failures" | tee -a "$LOG"
if [[ "$failures" -ne 0 ]]; then
  exit 1
fi
echo 'REGRESSION_SUITE=PASS_STAGE05_07_09_11_13_15_CURRENT_SHA_AND_STAGE12_ACCEPTED_SHA' | tee -a "$LOG"
