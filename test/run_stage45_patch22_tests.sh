#!/usr/bin/env bash
set -euo pipefail
root="$(git rev-parse --show-toplevel)"
cd "$root"
out="$(realpath -m "$RUNNER_TEMP/chapel-stage45-patch22-evidence")"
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
test "$(git rev-parse HEAD^)" = 62dca05c2ae99319005bb213ef2b6a87d9db3a96
git status --porcelain --untracked-files=all > "$out/worktree-status.txt"
test ! -s "$out/worktree-status.txt"
git merge-base --is-ancestor f3355bc0c41a4e1fd4392f9b55edab12a1af71ce HEAD
git diff --name-only f3355bc0c41a4e1fd4392f9b55edab12a1af71ce HEAD -- src test CANONICAL_NAMES_LOCK.sha256 | LC_ALL=C sort > "$out/paths.txt"
printf '%s\n' 'src/Patch22DistinctNames.chpl' 'test/stage45_patch22_tests.chpl' 'test/stage45_patch22_audit.py' 'test/run_stage45_patch22_tests.sh' | LC_ALL=C sort | diff -u - "$out/paths.txt"
test -z "$(git diff --name-only --diff-filter=a f3355bc0c41a4e1fd4392f9b55edab12a1af71ce HEAD -- src test)"
sha256sum -c CANONICAL_NAMES_LOCK.sha256 > "$out/verify.log"
test "$(git rev-parse HEAD:src/Patch18YearWalk.chpl)" = 07de5b17b75f513914c1c49112835aa268f84a73
test "$(git rev-parse HEAD:src/Patch19GuardedYearCache.chpl)" = 7bcd53b49c8cabcc2114f98ab603dfee3afc6d2b
test "$(git rev-parse HEAD:src/NormativeOracle.chpl)" = d04a3e4a1cb28cb02c5e7e85953645ffd131c572
if grep -E 'NormativeOracle|GateOracle' src/Patch22DistinctNames.chpl; then exit 1; else test "$?" = 1; fi
echo 'STAGE_45_PATCH22_ISOLATION=PASS' >> "$out/verify.log"
export PYTHONDONTWRITEBYTECODE=1 CHPL_RT_NUM_THREADS_PER_LOCALE=2
ulimit -v 4194304
chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"
timeout --kill-after=5s 30s python3 -B test/stage45_patch22_audit.py --self-test > "$out/selftest.log" 2>&1
grep -Fxq 'STAGE_45_PATCH22_AUDITOR_SELFTEST=PASS|rejected=9' "$out/selftest.log"
set +e
timeout --kill-after=10s 240s chpl -M src -M test test/stage45_patch22_tests.chpl -o "$scratch/stage45" > "$out/compile.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/compile.exit"
test "$rc" = 0
set +e
timeout --kill-after=5s 120s "$scratch/stage45" > "$out/native.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/native.exit"
test "$rc" = 0
test "$(grep -Fxc 'STAGE_45_PATCH22_GREEN' "$out/native.log")" = 1
set +e
timeout --kill-after=5s 30s python3 -B test/stage45_patch22_audit.py "$out/native.log" > "$out/differential.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/audit.exit"
cat "$out/differential.log"
test "$rc" = 0
grep -Fxq 'STAGE_45_PATCH22_DIFFERENTIAL=PASS|natural=18|edge=8|bypass=22|equal=4|small=2365' "$out/differential.log"
echo 'STAGE_45_PATCH22_NATIVE_GATE=PASS'
