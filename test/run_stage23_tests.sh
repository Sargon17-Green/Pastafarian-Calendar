#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="$RUNNER_TEMP/chapel-stage23-evidence"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Докази етапу 23 мають бути поза робочим деревом." >&2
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

if grep -Fq 'use NormativeOracle' src/MonsterBootstrap.chpl src/LegacyPostStir12.chpl; then
  exit 1
fi
grep -Fq 'ctx.patch11OrderAt46Latch = ctx.discovery11OrderAtDrop46;' src/MonsterBootstrap.chpl
grep -Fq 'ctx.patch11QueryOrder = ctx.patch11OrderAt46Latch;' src/MonsterBootstrap.chpl
grep -Fq 'ctx.patch11LatchWriteCount = 1;' src/MonsterBootstrap.chpl
[[ "$(grep -Fc 'ctx.patch11OrderAt46Latch =' src/MonsterBootstrap.chpl)" -eq 1 ]]
latch_line="$(grep -nF 'ctx.patch11OrderAt46Latch = ctx.discovery11OrderAtDrop46;' src/MonsterBootstrap.chpl | cut -d: -f1)"
post_line="$(grep -nF 'const post = legacyPostStir12(ctx.discovery11PrePostStirBowls);' src/MonsterBootstrap.chpl | tail -n1 | cut -d: -f1)"
test "$latch_line" -lt "$post_line"
echo 'STAGE_23_LATCH_BEFORE_POSTSTIR_STATIC=PASS' >> "$out/verify.log"

chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"

ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
timeout --kill-after=10s 240s \
  chpl -M src -M test test/stage23_patch11_tests.chpl \
  -o "$scratch/stage23-patch11" > "$out/compile.log" 2>&1

set +e
timeout --kill-after=10s 120s "$scratch/stage23-patch11" \
  > "$out/native.log" 2>&1
native_exit=$?
set -e
printf 'NATIVE_EXIT=%s\n' "$native_exit" >> "$out/native.log"

if [[ "$native_exit" -ne 0 ]]; then
  echo "Очікуваний код завершення нативної перевірки Patch11 на етапі 23 дорівнює 0. Отримано $native_exit." >&2
  exit 1
fi
grep -Fxq 'STAGE_23_PATCH11_GREEN=CONFIRMED' "$out/native.log"
python3 -B test/stage23_patch11_audit.py "$out/native.log" > "$out/differential.log"
grep -Fxq 'STAGE_23_DIFFERENTIAL_RESULT=PASS' "$out/differential.log"
echo 'STAGE_23_NATIVE_GATE=PASS'
