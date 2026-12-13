#!/usr/bin/env bash
set -euo pipefail
root="$(git rev-parse --show-toplevel)"
cd "$root"
out="${1:-${RUNNER_TEMP:-$(dirname "$root")}/chapel-stage17-evidence}"
out="$(realpath -m "$out")"
case "$out/" in "$root/"*) echo "Докази етапу 17 мають бути поза робочим деревом." >&2; exit 2;; esac
mkdir -p "$out"
test -z "$(ls -A "$out")"
scratch="$(mktemp -d)"
finish() {
  rc=$?
  trap - EXIT
  rm -rf -- "$scratch" || rc=1
  printf '%s\n' "$rc" > "$out/runner.exit"
  (cd "$out"; find . -maxdepth 1 -type f ! -name manifest.sha256 -print0 | sort -z | xargs -0 sha256sum > manifest.sha256) || rc=1
  exit "$rc"
}
trap finish EXIT
git diff --exit-code
git diff --cached --exit-code
printf 'SOURCE_HEAD=%s\nSOURCE_TREE=%s\n' "$(git rev-parse HEAD)" "$(git rev-parse HEAD^{tree})" > "$out/source.txt"
while read -r expected path; do
  test -n "$expected" || continue
  actual="$(git cat-file blob "HEAD:$path" | sha256sum | cut -d' ' -f1)"
  test "$actual" = "$expected"
done < CANONICAL_NAMES_LOCK.sha256
echo 'CANONICAL_NAMES_LOCK=PASS' > "$out/verify.log"
if grep -Fq 'use NormativeOracle' src/MonsterBootstrap.chpl src/Patch08Adapter.chpl src/LegacyPermutationOrder.chpl src/Patch07Adapter.chpl src/Patch06Adapter.chpl src/LegacyVisibleDrop.chpl src/LegacyPrior.chpl; then
  echo "Використання NormativeOracle дозволено лише в тестах." >&2; exit 1
fi
if grep -E 'hiddenByNearness|priorPatch|hiddenK' src/LegacyPrior.chpl; then
  echo "LegacyPrior має зберігати первісну історію лише видимих крапель." >&2; exit 1
fi
grep -Fq 'dropStore[i-back]' src/LegacyPrior.chpl
grep -Fq 'PATCH07_GRIND_TABLE_WITH_SENTINEL: [0..11]' src/Patch07Adapter.chpl
grep -Fq 'return oldPermutationUnrank0(dropValue - 1)' src/LegacyPermutationOrder.chpl
grep -Fq 'regularMod(dropValue - 1, 720) + 1' src/Patch08Adapter.chpl
grep -Fq 'const legacyRank0 = oneBased - 1' src/Patch08Adapter.chpl
grep -Fq 'oldPermutationUnrank0(legacyRank0)' src/Patch08Adapter.chpl
grep -Fq 'PATCH_08_ONE_BASED_RANK_NORMALIZATION' src/MonsterBootstrap.chpl
echo 'STAGE_17_PRODUCTION_ORACLE_ISOLATION=PASS' >> "$out/verify.log"
echo 'STAGE_17_EXPLICIT_NORMALIZATION_CHAIN=PASS' >> "$out/verify.log"
echo 'STAGE_16_RAW_RANK_HISTORY_PRESERVED=PASS' >> "$out/verify.log"
chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"
ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
timeout --kill-after=10s 240s chpl -M src -M test test/stage17_patch08_tests.chpl -o "$scratch/stage17-patch08" > "$out/compile.log" 2>&1
set +e
timeout --kill-after=10s 60s "$scratch/stage17-patch08" > "$out/native.log" 2>&1
native_exit=$?
set -e
printf 'NATIVE_EXIT=%s\n' "$native_exit" >> "$out/native.log"
if [[ "$native_exit" -ne 0 ]]; then echo "Очікуваний код завершення нативної перевірки етапу 17 дорівнює 0. Отримано $native_exit." >&2; exit 1; fi
grep -Fxq 'STAGE_17_PATCH08_GREEN=PASS' "$out/native.log"
python3 test/stage17_patch08_audit.py "$out/native.log" > "$out/differential.log"
grep -Fxq 'STAGE_17_DIFFERENTIAL_RESULT=PASS' "$out/differential.log"
echo 'STAGE_17_NATIVE_GATE=PASS'
