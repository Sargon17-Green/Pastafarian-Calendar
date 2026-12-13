#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="$RUNNER_TEMP/chapel-stage37-evidence"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Докази етапу 37 мають бути поза робочим деревом." >&2
    exit 2
    ;;
esac

mkdir -p "$out"
test -z "$(ls -A "$out")"
scratch="$(mktemp -d)"

finish() {
  rc=$?
  trap - EXIT
  rm -rf -- "$scratch" || rc=1
  printf '%s\n' "$rc" > "$out/runner.exit"
  if ! (
    cd "$out"
    find . -maxdepth 1 -type f ! -name manifest.sha256 -print0 |
      sort -z |
      xargs -0 sha256sum > manifest.sha256
  ); then
    rc=1
    printf '1\n' > "$out/runner.exit"
    (
      cd "$out"
      find . -maxdepth 1 -type f ! -name manifest.sha256 -print0 |
        sort -z |
        xargs -0 sha256sum > manifest.sha256
    ) || true
  fi
  exit "$rc"
}
trap finish EXIT

git diff --exit-code
git diff --cached --exit-code
test "$(git rev-parse HEAD^)" = "6dffee70e53b3274edaf96f83012984c8a31414a"
test "$(git rev-parse HEAD^^)" = "55edad4934825cbd0f96d9c966512b426c0a5fdc"
git diff --quiet HEAD^ HEAD -- src
git diff --quiet 55edad4934825cbd0f96d9c966512b426c0a5fdc HEAD -- src
git status --porcelain --untracked-files=all > "$out/worktree-status.txt"
git ls-files --others -- src test docs .github > "$out/untracked-inputs.txt"
if [[ -s "$out/untracked-inputs.txt" ]]; then
  echo "Етап 37 відхиляє невідстежувані файли джерел, тестів, документації чи робочих процесів." >&2
  cat "$out/untracked-inputs.txt" >&2
  exit 1
fi

test "$(git rev-parse HEAD:src/NormativeOracle.chpl)" = d04a3e4a1cb28cb02c5e7e85953645ffd131c572
test "$(git rev-parse HEAD:src/ExactMath.chpl)" = efb2c550b1f357b95e5c1a830018631cfdeb7452
test "$(git rev-parse HEAD:src/SourceLanguageCatalog.chpl)" = db904918fee34488fa5585afb9041a3f24808195
test "$(git rev-parse HEAD:docs/STAGE36_DISCOVERY18_CONTRACT.md)" = 6b13d35434cbda2c864ba93d2ba0355230686b5c

printf 'SOURCE_HEAD=%s\nSOURCE_TREE=%s\nSOURCE_PARENT=%s\n' \
  "$(git rev-parse HEAD)" "$(git rev-parse HEAD^{tree})" "$(git rev-parse HEAD^)" \
  > "$out/source.txt"
printf '%s\n' 'STAGE_37_SOURCE_UNCHANGED=PASS' > "$out/verify.log"

chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"
ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2

set +e
timeout --kill-after=10s 180s chpl -M src -M test \
  test/stage37_discovery19_tests.chpl -o "$scratch/stage37" \
  > "$out/compile.log" 2>&1
compile_rc=$?
set -e
printf '%s\n' "$compile_rc" > "$out/compile.exit"
if [[ "$compile_rc" -ne 0 ]]; then
  printf 'STAGE_37_NATIVE_GATE=NOT_ACCEPTED\n'
  exit 1
fi

native_rc=0
for mode in structure api-first api-last; do
  set +e
  python3 test/run_checked_resource_gate.py \
    --label "STAGE37_$mode" \
    --stdout "$out/$mode.log" \
    --seconds 300 \
    --max-rss-kib 786432 \
    -- "$scratch/stage37" "--mode=$mode" \
    > "$out/$mode.resource-gate.log" 2>&1
  rc=$?
  set -e
  printf '%s\n' "$rc" > "$out/$mode.resource-gate.exit"
  if [[ "$rc" -ne 0 ]]; then
    native_rc=1
  fi
  case "$mode" in
    structure) marker='YEAR_5001_STRUCTURE_RESULT=PASS' ;;
    *) marker='YEAR_5001_API_RESULT=PASS' ;;
  esac
  if [[ "$rc" -eq 0 ]] && ! grep -Fxq "$marker" "$out/$mode.log"; then
    native_rc=1
  fi
done

if [[ "$native_rc" -ne 0 ]]; then
  printf 'STAGE_37_NATIVE_GATE=NOT_ACCEPTED\n'
  exit 1
fi

set +e
timeout --signal=TERM --kill-after=5s 30s \
  python3 -B test/stage37_discovery19_audit.py \
  "$out/structure.log" "$out/api-first.log" "$out/api-last.log" \
  src/SourceLanguageCatalog.chpl \
  > "$out/differential.log" 2>&1
audit_rc=$?
set -e
cat "$out/differential.log"
if [[ "$audit_rc" -ne 0 ]] || \
   ! grep -Fxq 'STAGE_37_CALENDAR_DATE_DIFFERENTIAL=PASS|targets=2|fields=10' "$out/differential.log"; then
  printf 'STAGE_37_NATIVE_GATE=NOT_ACCEPTED\n'
  exit 1
fi

printf 'STAGE_37_NATIVE_GATE=PASS\n'