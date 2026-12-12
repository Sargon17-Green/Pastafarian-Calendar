#!/usr/bin/env bash
set -euo pipefail
root="$(git rev-parse --show-toplevel)"
cd "$root"
out="$(realpath -m "$RUNNER_TEMP/chapel-stage55-audit-evidence")"
case "$out/" in "$root/"*) exit 2;; esac
mkdir -p "$out"
test -z "$(ls -A "$out")"
scratch="$(mktemp -d)"
finish() {
  rc=$?
  trap - EXIT
  rm -rf -- "$scratch" || rc=1
  printf '%s\n' "$rc" > "$out/runner.exit"
  if ! (cd "$out"; find . -maxdepth 1 -type f ! -name manifest.sha256 -print0 |
      sort -z | xargs -0 sha256sum > manifest.sha256); then
    rc=1
    printf '1\n' > "$out/runner.exit"
  fi
  exit "$rc"
}
trap finish EXIT
printf 'SOURCE_HEAD=%s\nSOURCE_TREE=%s\nSOURCE_PARENT=%s\n' \
  "$(git rev-parse HEAD)" "$(git rev-parse HEAD^{tree})" "$(git rev-parse HEAD^)" > "$out/source.txt"
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test "$(git rev-parse HEAD^)" = 6f11407b52e1b50bd59cde0b4cca812785691079
git status --porcelain --untracked-files=all > "$out/worktree-status.txt"
test ! -s "$out/worktree-status.txt"
git merge-base --is-ancestor dafade217526aaae814dcdfabc6fe35af5c0574b HEAD
git diff --name-only dafade217526aaae814dcdfabc6fe35af5c0574b HEAD -- src test CANONICAL_NAMES_LOCK.sha256 | LC_ALL=C sort > "$out/paths.txt"
printf '%s\n' 'test/AuditPrimitives.chpl' 'test/stage55_audit_tests.chpl' 'test/stage55_audit_audit.py' 'test/run_stage55_audit_tests.sh' 'test/AuditStructure.chpl' 'test/AuditReliability.chpl' 'test/stage55_far.py' | LC_ALL=C sort | diff -u - "$out/paths.txt"
test -z "$(git diff --name-only --diff-filter=a dafade217526aaae814dcdfabc6fe35af5c0574b HEAD -- src test)"
sha256sum -c CANONICAL_NAMES_LOCK.sha256 > "$out/verify.log"
test "$(git rev-parse HEAD:src/Patch18YearWalk.chpl)" = 07de5b17b75f513914c1c49112835aa268f84a73
test "$(git rev-parse HEAD:src/Patch19GuardedYearCache.chpl)" = 7bcd53b49c8cabcc2114f98ab603dfee3afc6d2b
test "$(git rev-parse HEAD:src/NormativeOracle.chpl)" = d04a3e4a1cb28cb02c5e7e85953645ffd131c572
if grep -E 'NormativeOracle|GateOracle' src/CalendarSpaghetti.chpl src/SauceWithScars.chpl; then exit 1; else test "$?" = 1; fi
test "$(git rev-parse HEAD:src)" = "$(git rev-parse dafade217526aaae814dcdfabc6fe35af5c0574b:src)"
if grep -E 'use (Time|Random)|getenv|DateTime|timeSinceEpoch|randomStream' src/CalendarSpaghetti.chpl src/SauceWithScars.chpl; then exit 1; else test "$?" = 1; fi
echo 'STAGE_55_AUDIT_ISOLATION=PASS' >> "$out/verify.log"
export PYTHONDONTWRITEBYTECODE=1 CHPL_RT_NUM_THREADS_PER_LOCALE=2
ulimit -v 4194304
chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"
timeout --kill-after=5s 30s python3 -B test/stage55_audit_audit.py --self-test > "$out/selftest.log" 2>&1
grep -Fxq 'STAGE_55_AUDIT_AUDITOR_SELFTEST=PASS|rejected=9' "$out/selftest.log"
set +e
timeout --kill-after=10s 240s chpl --fast --checks -M src -M test test/stage55_audit_tests.chpl -o "$scratch/stage55" > "$out/compile.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/compile.exit"
test "$rc" = 0
: > "$out/cases.log"
: > "$out/native.log"
: > "$out/walk.log"
run_case() {
  local number="$1" file="$2" began="$SECONDS" status=0
  shift 2
  timeout --kill-after=5s 120s "$scratch/stage55" "--probe=$number" "$@" >> "$file" 2>> "$out/errors.log" || status=$?
  printf '%s|%s|%s\n' "$number" "$status" "$((SECONDS-began))" >> "$out/cases.log"
  if ((status!=0)); then
    printf '%s\n' "$status" > "$out/native.exit"
    tail -c 1500 "$out/errors.log"
    tail -c 1200 "$file"
    exit "$status"
  fi
}
for probe in 1 2 3; do run_case "$probe" "$out/native.log"; done
LC_ALL=C run_case 4 "$out/catalog-c.log"
LC_ALL=C.UTF-8 run_case 4 "$out/catalog-utf.log"
cmp "$out/catalog-c.log" "$out/catalog-utf.log"
cat "$out/catalog-c.log" >> "$out/native.log"
run_case 101 "$out/native.log"
timeout --kill-after=5s 120s python3 -B test/stage55_far.py --generate > "$out/expected-years.log"
for ((block=0;block<20;block++)); do
  steps=250
  if ((block==19)); then steps=251; fi
  args=()
  if ((block>0)); then
    IFS='|' read -r prefix y a b l r < <(tail -n 1 "$out/walk.log")
    test "$prefix" = YEAR
    test "$y" -eq "$((5000-250*block))"
    args=("--firstYear=$y" "--gateLeft=$a" "--gateRight=$b" "--dayLeft=$l" "--dayRight=$r")
  fi
  run_case 5 "$out/walk.log" "--steps=$steps" "${args[@]}"
done
cmp "$out/walk.log" "$out/expected-years.log"
for probe in 102 103; do run_case "$probe" "$out/native.log"; done
echo STAGE_55_AUDIT_GREEN >> "$out/native.log"
echo 0 > "$out/native.exit"
test "$(grep -Fxc 'STAGE_55_AUDIT_GREEN' "$out/native.log")" = 1
set +e
timeout --kill-after=5s 30s python3 -B test/stage55_audit_audit.py "$out/native.log" > "$out/differential.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/audit.exit"
cat "$out/differential.log"
test "$rc" = 0
grep -Fxq 'STAGE_55_AUDIT_DIFFERENTIAL=PASS|dates=15|fields=75|years=5001|names=64|locales=2' "$out/differential.log"
echo 'STAGE_55_AUDIT_NATIVE_GATE=PASS'
