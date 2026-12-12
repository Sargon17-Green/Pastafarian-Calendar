#!/usr/bin/env bash
set -euo pipefail
root="$(git rev-parse --show-toplevel)"
cd "$root"
out="$(realpath -m "$RUNNER_TEMP/chapel-stage37-patch18-evidence")"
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
test "$(git rev-parse HEAD^)" = aab16636d6240f53c195a7aea543b9b07caa9859
git status --porcelain --untracked-files=all > "$out/worktree-status.txt"
test ! -s "$out/worktree-status.txt"
git diff --quiet 944f6f0935343e0d81fa533a9f5494db1205fcc5 HEAD -- src test CANONICAL_NAMES_LOCK.sha256 \
  ':(exclude)src/Patch18YearWalk.chpl' \
  ':(exclude)test/stage37_patch18_tests.chpl' \
  ':(exclude)test/stage37_patch18_audit.py' \
  ':(exclude)test/run_stage37_patch18_tests.sh' \
  ':(exclude)test/fixtures/stage36_patch18_years.txt'
sha256sum -c CANONICAL_NAMES_LOCK.sha256 > "$out/verify.log"
test "$(git rev-parse HEAD:src/NormativeOracle.chpl)" = d04a3e4a1cb28cb02c5e7e85953645ffd131c572
test "$(git rev-parse HEAD:src/ExactMath.chpl)" = efb2c550b1f357b95e5c1a830018631cfdeb7452
! grep -Fq 'NormativeOracle' src/Patch18YearWalk.chpl test/stage37_patch18_tests.chpl
git diff --quiet aab16636d6240f53c195a7aea543b9b07caa9859 HEAD -- test/stage37_patch18_audit.py test/fixtures/stage36_patch18_years.txt
echo 'STAGE_37_ACTUAL_ORACLE_IMPORT_ABSENT=PASS' >> "$out/verify.log"
echo 'STAGE_37_PRIOR_SOURCE_AND_TESTS_UNCHANGED=PASS' >> "$out/verify.log"
snapshot=test/fixtures/stage36_patch18_years.txt
printf '%s  %s\n' 6f5475de0ebb0c71d7d75bb11b4bcb10ae041e795364a15dec28906c6d32b261 "$snapshot" | sha256sum -c - >> "$out/verify.log"
cp "$snapshot" "$out/frozen-years.txt"
export PYTHONDONTWRITEBYTECODE=1 CHPL_RT_NUM_THREADS_PER_LOCALE=2
ulimit -v 4194304
chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"
timeout --kill-after=5s 30s python3 -B test/stage37_patch18_audit.py "$snapshot" --self-test > "$out/selftest.log" 2>&1
grep -Fxq 'STAGE_37_PATCH18_AUDITOR_SELFTEST=PASS|rejected=9' "$out/selftest.log"
set +e
timeout --kill-after=10s 240s chpl -M src -M test test/stage37_patch18_tests.chpl -o "$scratch/stage37" > "$out/compile.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/compile.exit"
test "$rc" = 0
set +e
timeout --kill-after=5s 120s "$scratch/stage37" > "$out/native.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/native.exit"
test "$rc" = 0
test "$(grep -Fxc 'STAGE_37_PATCH18_GREEN' "$out/native.log")" = 1
set +e
timeout --kill-after=5s 30s python3 -B test/stage37_patch18_audit.py "$snapshot" "$out/native.log" > "$out/differential.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/audit.exit"
cat "$out/differential.log"
test "$rc" = 0
grep -Fxq 'STAGE_37_PATCH18_DIFFERENTIAL=PASS|boundaries=9|mismatches=6|controls=3|next=4|previous=4|estimates=8' "$out/differential.log"
echo 'STAGE_37_PATCH18_NATIVE_GATE=PASS'
