#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="${1:-${RUNNER_TEMP:-$(dirname "$root")}/chapel-stage13-evidence}"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Докази етапу 13 мають бути поза робочим деревом." >&2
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
  (
    cd "$out"
    find . -maxdepth 1 -type f ! -name manifest.sha256 -print0 |
      sort -z |
      xargs -0 sha256sum > manifest.sha256
  ) || rc=1
  exit "$rc"
}
trap finish EXIT

git diff --exit-code
git diff --cached --exit-code
printf 'SOURCE_HEAD=%s\nSOURCE_TREE=%s\n' \
  "$(git rev-parse HEAD)" "$(git rev-parse HEAD^{tree})" > "$out/source.txt"

while read -r expected path; do
  test -n "$expected" || continue
  actual="$(git cat-file blob "HEAD:$path" | sha256sum | cut -d' ' -f1)"
  test "$actual" = "$expected"
done < CANONICAL_NAMES_LOCK.sha256
echo 'CANONICAL_NAMES_LOCK=PASS' > "$out/verify.log"

if grep -Fq 'use NormativeOracle' src/MonsterBootstrap.chpl src/LegacyPrior.chpl src/Patch06Adapter.chpl src/LegacyHiddenDrops.chpl src/Patch05Adapter.chpl; then
  echo "Використання NormativeOracle дозволено лише в тестах." >&2
  exit 1
fi
if grep -E 'hiddenByNearness|priorPatch|hiddenK' src/LegacyPrior.chpl; then
  echo "LegacyPrior має зберігати первісну історію лише видимих крапель." >&2
  exit 1
fi
grep -Fq 'dropStore[i-back]' src/LegacyPrior.chpl
echo 'STAGE_13_PRODUCTION_ORACLE_ISOLATION=PASS' >> "$out/verify.log"
echo 'STAGE_13_STAGE12_LEGACY_PRIOR_PRESERVED=PASS' >> "$out/verify.log"

chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"

ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
timeout --kill-after=10s 240s \
  chpl -M src -M test test/stage13_patch06_tests.chpl \
  -o "$scratch/stage13-patch06" > "$out/compile.log" 2>&1

set +e
timeout --kill-after=10s 60s "$scratch/stage13-patch06" \
  > "$out/native.log" 2>&1
native_exit=$?
set -e
printf 'NATIVE_EXIT=%s\n' "$native_exit" >> "$out/native.log"

if [[ "$native_exit" -ne 0 ]]; then
  echo "Нативна перевірка Patch06 на етапі 13 має пройти успішно (GREEN, код 0). Отримано $native_exit." >&2
  exit 1
fi
grep -Fxq 'STAGE_13_PATCH_06_RESULT=PASS' "$out/native.log"
python3 test/stage13_patch06_audit.py "$out/native.log" > "$out/differential.log"
grep -Fxq 'STAGE_13_DIFFERENTIAL_RESULT=PASS' "$out/differential.log"
echo 'STAGE_13_NATIVE_GATE=PASS'
