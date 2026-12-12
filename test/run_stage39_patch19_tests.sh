#!/usr/bin/env bash
set -euo pipefail
root="$(git rev-parse --show-toplevel)"
cd "$root"
out="$(realpath -m "$RUNNER_TEMP/chapel-stage39-patch19-evidence")"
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
test "$(git rev-parse HEAD^)" = 94d7469b6de7a7ed21a76ee76459be55db857c3c
git status --porcelain --untracked-files=all > "$out/worktree-status.txt"
test ! -s "$out/worktree-status.txt"
git diff --quiet 47b42388e3033e33295ad029cff5f0a4e83d9440 HEAD -- src test CANONICAL_NAMES_LOCK.sha256 \
  ':(exclude)src/Patch19GuardedYearCache.chpl' \
  ':(exclude)test/stage39_patch19_tests.chpl' \
  ':(exclude)test/stage39_patch19_audit.py' \
  ':(exclude)test/run_stage39_patch19_tests.sh' \
  ':(exclude)test/fixtures/stage38_discovery19_baselines.txt'
sha256sum -c CANONICAL_NAMES_LOCK.sha256 > "$out/verify.log"
test "$(git rev-parse HEAD:src/Discovery19YearNumberCache.chpl)" = 0b52d89faf0f0d4e279273a3e7282abb307798dd
test "$(git rev-parse HEAD:src/Patch18YearWalk.chpl)" = 07de5b17b75f513914c1c49112835aa268f84a73
test "$(git rev-parse HEAD:src/NormativeOracle.chpl)" = d04a3e4a1cb28cb02c5e7e85953645ffd131c572
! grep -Fq 'NormativeOracle' src/Patch19GuardedYearCache.chpl
echo 'STAGE_39_LEGACY_AND_PRIOR_SOURCE_TESTS_UNCHANGED=PASS' >> "$out/verify.log"
snapshot=test/fixtures/stage38_discovery19_baselines.txt
printf '%s  %s\n' 77e7f30861a365317c36392767ed06feeef8e6b510441816750ffebda7711f30 "$snapshot" | sha256sum -c - >> "$out/verify.log"
cp "$snapshot" "$out/frozen-baselines.txt"
export PYTHONDONTWRITEBYTECODE=1 CHPL_RT_NUM_THREADS_PER_LOCALE=2
ulimit -v 4194304
chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"
timeout --kill-after=5s 30s python3 -B test/stage39_patch19_audit.py "$snapshot" --self-test > "$out/selftest.log" 2>&1
grep -Fxq 'STAGE_39_PATCH19_AUDITOR_SELFTEST=PASS|rejected=9' "$out/selftest.log"
set +e
timeout --kill-after=10s 240s chpl -M src -M test test/stage39_patch19_tests.chpl -o "$scratch/stage39" > "$out/compile.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/compile.exit"
test "$rc" = 0
set +e
timeout --kill-after=5s 120s "$scratch/stage39" > "$out/native.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/native.exit"
test "$rc" = 0
test "$(grep -Fxc 'STAGE_39_PATCH19_GREEN' "$out/native.log")" = 1
set +e
timeout --kill-after=5s 30s python3 -B test/stage39_patch19_audit.py "$snapshot" "$out/native.log" > "$out/differential.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/audit.exit"
cat "$out/differential.log"
test "$rc" = 0
grep -Fxq 'STAGE_39_PATCH19_DIFFERENTIAL=PASS|baselines=4|legacy_wrong=3|patched_wrong=0|cold=3|hits=2|replacements=4|probes=7' "$out/differential.log"
echo 'STAGE_39_PATCH19_NATIVE_GATE=PASS'
