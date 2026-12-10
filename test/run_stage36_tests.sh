#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="$RUNNER_TEMP/chapel-stage36-evidence"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Докази етапу 36 мають бути поза робочим деревом." >&2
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
git status --porcelain --untracked-files=all > "$out/worktree-status.txt"
git ls-files --others -- src test docs .github > "$out/untracked-inputs.txt"
if [[ -s "$out/untracked-inputs.txt" ]]; then
  echo "Етап 36 відхиляє непідконтрольні файли коду або документації." >&2
  cat "$out/untracked-inputs.txt" >&2
  exit 1
fi

test "$(git rev-parse HEAD^)" = "9a640ad1826f0e8cefeaf7e921acb14a37aee8e2"
git diff --quiet HEAD^ HEAD -- src
printf 'SOURCE_HEAD=%s\nSOURCE_TREE=%s\nSOURCE_PARENT=%s\n' \
  "$(git rev-parse HEAD)" "$(git rev-parse HEAD^{tree})" "$(git rev-parse HEAD^)" \
  > "$out/source.txt"

test "$(git rev-parse HEAD:src/NormativeOracle.chpl)" = d04a3e4a1cb28cb02c5e7e85953645ffd131c572
test "$(git rev-parse HEAD:src/ExactMath.chpl)" = efb2c550b1f357b95e5c1a830018631cfdeb7452
test "$(git rev-parse HEAD:src/SourceLanguageCatalog.chpl)" = db904918fee34488fa5585afb9041a3f24808195
echo 'STAGE_36_PRODUCTION_SOURCE_UNCHANGED=PASS' > "$out/verify.log"

chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"
ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2

timeout --kill-after=10s 240s chpl -M src -M test \
  test/stage36_discovery18_tests.chpl -o "$scratch/stage36" \
  > "$out/compile.log" 2>&1

set +e
timeout --kill-after=5s 120s "$scratch/stage36" > "$out/native.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/native.exit"
test "$rc" -eq 0
test "$(grep -Fxc 'STAGE_36_DISCOVERY18_GREEN' "$out/native.log")" -eq 1

timeout --kill-after=5s 30s python3 -B test/stage36_discovery18_audit.py \
  "$out/native.log" > "$out/differential.log" 2>&1
grep -Fxq 'STAGE_36_DIFFERENTIAL=PASS|gates='"$(grep -c '^GATE|' "$out/native.log")"'|year5000_candidates=43|next=2|previous=2|boundaries=9|streams=5' "$out/differential.log"
timeout --kill-after=5s 30s python3 -B test/stage36_stream_origin_audit.py \
  "$out/native.log" > "$out/stream-origin-audit.log" 2>&1
grep -Fxq 'STAGE_36_STREAM_ORIGIN_AUDIT=PASS|streams=5/5|live_rejections=0|rejection_probes=6/6' "$out/stream-origin-audit.log"
echo 'STAGE_36_NATIVE_GATE=PASS'
