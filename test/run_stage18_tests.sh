#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="${1:-${RUNNER_TEMP:-$(dirname "$root")}/chapel-stage18-evidence}"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Докази етапу 18 мають бути поза робочим деревом." >&2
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
printf 'SOURCE_HEAD=%s\nSOURCE_TREE=%s\n' \
  "$(git rev-parse HEAD)" "$(git rev-parse HEAD^{tree})" > "$out/source.txt"

while read -r expected path; do
  test -n "$expected" || continue
  actual="$(git cat-file blob "HEAD:$path" | sha256sum | cut -d' ' -f1)"
  test "$actual" = "$expected"
done < CANONICAL_NAMES_LOCK.sha256
echo 'CANONICAL_NAMES_LOCK=PASS' > "$out/verify.log"

if grep -Fq 'use NormativeOracle' \
  src/MonsterBootstrap.chpl src/LegacyBowlPours.chpl src/Discovery09Adapter.chpl \
  src/LegacyPermutationOrder.chpl src/Patch08Adapter.chpl \
  src/Patch07Adapter.chpl src/Patch06Adapter.chpl \
  src/LegacyVisibleDrop.chpl src/LegacyPrior.chpl; then
  echo "Використання NormativeOracle дозволено лише в тестах." >&2
  exit 1
fi
if grep -E 'hiddenByNearness|priorPatch|hiddenK' src/LegacyPrior.chpl; then
  echo "LegacyPrior має зберігати первісну історію лише видимих крапель." >&2
  exit 1
fi
if grep -Fq 'regularMod' src/Discovery09Adapter.chpl; then
  echo "Discovery09 має використовувати ранг етапу 17 без повторної нормалізації." >&2
  exit 1
fi
grep -Fq 'return oldPermutationUnrank0(dropValue - 1)' src/LegacyPermutationOrder.chpl
grep -Fq 'regularMod(dropValue - 1, 720) + 1' src/Patch08Adapter.chpl
grep -Fq 'const legacyRank0 = oneBased - 1' src/Patch08Adapter.chpl
grep -Fq 'oldPermutationUnrank0(legacyRank0)' src/Patch08Adapter.chpl
grep -Fq 'oldPermutationUnrank0(result.reverseRank0)' src/Discovery09Adapter.chpl
if grep -Eq 'Discovery09Adapter|legacyReverseLexicographicOrder' src/MonsterBootstrap.chpl src/LegacyBowlPours.chpl; then
  echo "Діагностика зворотного ранжування має залишатися за межами виробничого маршруту." >&2
  exit 1
fi
grep -Fq 'ctx.discovery09Pours = legacyPours(' src/MonsterBootstrap.chpl
grep -Fq 'return oldBowls[position]' src/LegacyBowlPours.chpl
grep -Fq 'DISCOVERY_09_FIXED_BOWL_POURS' src/MonsterBootstrap.chpl
grep -Fq 'PATCH_08_ONE_BASED_RANK_NORMALIZATION' src/MonsterBootstrap.chpl
echo 'STAGE_17_PATCH08_REGRESSION_PRESERVED=PASS' >> "$out/verify.log"
echo 'STAGE_18_PRODUCTION_ORACLE_ISOLATION=PASS' >> "$out/verify.log"
echo 'STAGE_18_FIXED_BOWL_ROUTE=PASS' >> "$out/verify.log"

chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"

ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
timeout --kill-after=10s 240s \
  chpl -M src -M test test/stage18_discovery09_tests.chpl \
  -o "$scratch/stage18-discovery09" > "$out/compile.log" 2>&1

set +e
timeout --kill-after=10s 60s "$scratch/stage18-discovery09" \
  > "$out/native.log" 2>&1
native_exit=$?
set -e
printf 'NATIVE_EXIT=%s\n' "$native_exit" >> "$out/native.log"

if [[ "$native_exit" -ne 1 ]]; then
  echo "На етапі 18 Discovery09 має відтворити очікувану розбіжність через фіксовану чашу (код завершення 1). Отримано $native_exit." >&2
  exit 1
fi
grep -Fxq 'STAGE_18_DISCOVERY09_EXPECTED_RED=CONFIRMED' "$out/native.log"
grep -Fxq 'STAGE_18_FIXED_POURS_EXPECTED_RED=CONFIRMED' "$out/native.log"
python3 -B test/stage18_discovery09_audit.py "$out/native.log" > "$out/differential.log"
python3 -B test/stage18_pours_audit.py "$out/native.log" >> "$out/differential.log"
grep -Fxq 'STAGE_18_POUR_DIFFERENTIAL=PASS_EXPECTED_RED' "$out/differential.log"
grep -Fxq 'STAGE_18_DIFFERENTIAL_RESULT=PASS_EXPECTED_RED' "$out/differential.log"
echo 'STAGE_18_NATIVE_GATE=PASS_EXPECTED_RED'
