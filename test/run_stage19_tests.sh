#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="${1:-${RUNNER_TEMP:-$(dirname "$root")}/chapel-stage19-evidence}"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Докази етапу 19 мають бути поза робочим деревом." >&2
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
  src/MonsterBootstrap.chpl src/Patch09BowlAlias.chpl src/LegacyBowlPours.chpl \
  src/Discovery09Adapter.chpl src/LegacyPermutationOrder.chpl src/Patch08Adapter.chpl \
  src/Patch07Adapter.chpl src/Patch06Adapter.chpl src/LegacyVisibleDrop.chpl \
  src/LegacyPrior.chpl; then
  echo "Використання NormativeOracle дозволено лише в тестах." >&2
  exit 1
fi
grep -Fq 'return oldBowls[position]' src/LegacyBowlPours.chpl
grep -Fq 'return oldBowls[bowlAlias[position]]' src/Patch09BowlAlias.chpl
grep -Fq 'ctx.discovery09Pours = legacyPours(' src/MonsterBootstrap.chpl
grep -Fq 'ctx.patch09BowlAlias = installOrderAliases(ctx.patch08Order)' src/MonsterBootstrap.chpl
grep -Fq 'ctx.patch09Pours = patchedPours(' src/MonsterBootstrap.chpl
grep -Fq 'PATCH_09_POSITION_TO_BOWL_ALIAS' src/MonsterBootstrap.chpl
grep -Fq 'DISCOVERY_09_FIXED_BOWL_POURS' src/MonsterBootstrap.chpl
grep -Fq 'PATCH_08_ONE_BASED_RANK_NORMALIZATION' src/MonsterBootstrap.chpl
if grep -E 'vaultOld|pending|stir' src/Patch09BowlAlias.chpl; then
  echo "Створення знімка, перемішування та відкладені записи дозволені лише на етапах після Patch09." >&2
  exit 1
fi
echo 'STAGE_18_FIXED_BOWL_SCAR_PRESERVED=PASS' >> "$out/verify.log"
echo 'STAGE_19_ALIAS_ROUTE=PASS' >> "$out/verify.log"

chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"

ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
timeout --kill-after=10s 240s \
  chpl -M src -M test test/stage19_patch09_tests.chpl \
  -o "$scratch/stage19-patch09" > "$out/compile.log" 2>&1

set +e
timeout --kill-after=10s 60s "$scratch/stage19-patch09" \
  > "$out/native.log" 2>&1
native_exit=$?
set -e
printf 'NATIVE_EXIT=%s\n' "$native_exit" >> "$out/native.log"

if [[ "$native_exit" -ne 0 ]]; then
  echo "Очікуваний код завершення нативної перевірки Patch09 на етапі 19 дорівнює 0. Отримано $native_exit." >&2
  exit 1
fi
grep -Fxq 'STAGE_19_PATCH09_GREEN=PASS' "$out/native.log"
python3 -B test/stage19_pours_audit.py "$out/native.log" > "$out/differential.log"
grep -Fxq 'STAGE_19_DIFFERENTIAL_RESULT=PASS' "$out/differential.log"
echo 'STAGE_19_NATIVE_GATE=PASS'
