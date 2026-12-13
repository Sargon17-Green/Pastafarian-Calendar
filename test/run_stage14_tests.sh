#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="${1:-${RUNNER_TEMP:-$(dirname "$root")}/chapel-stage14-evidence}"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Докази етапу 14 мають бути поза робочим деревом." >&2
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

if grep -Fq 'use NormativeOracle' src/MonsterBootstrap.chpl src/LegacyVisibleDrop.chpl src/LegacyPrior.chpl src/Patch06Adapter.chpl; then
  echo "Використання NormativeOracle дозволено лише в тестах." >&2
  exit 1
fi
if grep -E 'hiddenByNearness|priorPatch|hiddenK' src/LegacyPrior.chpl; then
  echo "LegacyPrior має зберігати первісну історію лише видимих крапель." >&2
  exit 1
fi
grep -Fq 'dropStore[i-back]' src/LegacyPrior.chpl
grep -Fq 'LEGACY_VISIBLE_GRINDS: [0..10]' src/LegacyVisibleDrop.chpl
grep -Fq 'if grind > 10' src/LegacyVisibleDrop.chpl
echo 'STAGE_14_PRODUCTION_ORACLE_ISOLATION=PASS' >> "$out/verify.log"
echo 'STAGE_14_STAGE12_LEGACY_PRIOR_PRESERVED=PASS' >> "$out/verify.log"

chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"

ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
timeout --kill-after=10s 240s \
  chpl -M src -M test test/stage14_discovery07_tests.chpl \
  -o "$scratch/stage14-discovery07" > "$out/compile.log" 2>&1

set +e
timeout --kill-after=10s 60s "$scratch/stage14-discovery07" \
  > "$out/native.log" 2>&1
native_exit=$?
set -e
printf 'NATIVE_EXIT=%s\n' "$native_exit" >> "$out/native.log"

if [[ "$native_exit" -ne 1 ]]; then
  echo "На етапі 14 Discovery07 має відтворити очікуваний історичний дефект (код завершення 1). Отримано $native_exit." >&2
  exit 1
fi
grep -Fxq 'STAGE_14_DISCOVERY07_EXPECTED_RED=CONFIRMED' "$out/native.log"
python3 test/stage14_discovery07_audit.py "$out/native.log" > "$out/differential.log"
grep -Fxq 'STAGE_14_DIFFERENTIAL_RESULT=PASS_EXPECTED_RED' "$out/differential.log"
echo 'STAGE_14_NATIVE_GATE=PASS_EXPECTED_RED'
