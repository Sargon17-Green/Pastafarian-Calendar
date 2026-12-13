#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
out="$RUNNER_TEMP/chapel-direct"
mkdir "$out"
finish() {
  rc=$?
  trap - EXIT
  printf '%s\n' "$rc" > "$out/runner.exit"
  (cd "$out" && find . -type f ! -name manifest.sha256 -print0 | sort -z | xargs -0 sha256sum > manifest.sha256)
  exit "$rc"
}
trap finish EXIT
printf 'SOURCE_HEAD=%s\nSOURCE_TREE=%s\nSOURCE_PARENT=%s\nSRC_TREE=%s\n' \
  "$(git rev-parse HEAD)" "$(git rev-parse HEAD^{tree})" "$(git rev-parse HEAD^)" "$(git rev-parse HEAD:src)" > "$out/source.txt"
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test -z "$(git status --porcelain --untracked-files=all)"
base=33ece4fd2e82da2e53d0085dab8b9748999d2314
git merge-base --is-ancestor "$base" HEAD
test "$(git rev-parse "$base:src")" = a535a98e5a9b19c06aa2eb81f4895d849e9b6c96
test "$(git rev-parse HEAD:src)" = 0c5e7fecb79261ed4606852577c914aafc953691
test "$(git diff --name-only "$base" HEAD -- src)" = src/Discovery09Adapter.chpl
git diff --exit-code "$base" HEAD -- CANONICAL_NAMES_LOCK.sha256 docs/STAGE55_YEAR_WALK.txt docs/STAGE55_EVIDENCE_20261212.json
sha256sum -c CANONICAL_NAMES_LOCK.sha256 > "$out/catalog.log"
chpl --version > "$out/compiler.txt"
grep -Fxq 'chpl version 2.10.0' "$out/compiler.txt"
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
ulimit -v 4194304
bin="$RUNNER_TEMP/stage55-direct"
rc=0
timeout --kill-after=10s 240s chpl --fast --checks -M src test/stage55_direct.chpl -o "$bin" > "$out/compile.log" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$out/compile.exit"
if [[ $rc != 0 ]]; then tail -c 2000 "$out/compile.log"; exit "$rc"; fi
run_part() {
  local rc=0
  /usr/bin/time -f '%e %M %x' -o "$out/$1.time" timeout --kill-after=5s 120s "$bin" "--part=$1" > "$out/$1.log" 2> "$out/$1.err" || rc=$?
  printf '%s\n' "$rc" > "$out/$1.exit"
  if [[ $rc != 0 ]]; then tail -c 1800 "$out/$1.err"; exit "$rc"; fi
  grep -Fx "DIRECT|$1|PASS" "$out/$1.log"
}
if [[ "${1:-all}" == remaining ]]; then
  prior=83d42bf5f49d2472df6c564dba7de7ef7ba6228b
  git merge-base --is-ancestor "$prior" HEAD
  git diff --exit-code "$prior" HEAD -- src CANONICAL_NAMES_LOCK.sha256
  printf '%s\n' "$prior" > "$out/previous.txt"
  run_part 9
  run_part 10
  echo 'STAGE55_DIRECT_REMAINING=PASS|parts=9,10'
  exit 0
fi
test "${1:-all}" = all
run_part 1
run_part 2
run_part 3
run_part 4
run_part 5
run_part 6
run_part 7
run_part 8
run_part 9
run_part 10
echo 'STAGE55_DIRECT_CHAPEL=PASS'
