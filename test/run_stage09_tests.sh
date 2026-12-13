#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="${1:-${RUNNER_TEMP:-$(dirname "$root")}/chapel-stage09-evidence}"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Докази етапу 9 мають бути поза робочим деревом." >&2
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

if grep -Fq 'use NormativeOracle' \
    src/MonsterBootstrap.chpl src/LegacyStoneMutation.chpl src/Patch04Adapter.chpl; then
  echo "Використання NormativeOracle дозволено лише в тестах." >&2
  exit 1
fi
echo 'PRODUCTION_ORACLE_ISOLATION=PASS' >> "$out/verify.log"

chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"

ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
timeout --kill-after=10s 240s \
  chpl -M src -M test test/stage09_patch04_tests.chpl \
  -o "$scratch/stage09-patch04" > "$out/compile.log" 2>&1

set +e
timeout --kill-after=10s 60s "$scratch/stage09-patch04" \
  > "$out/native.log" 2>&1
native_exit=$?
set -e
printf 'NATIVE_EXIT=%s\n' "$native_exit" >> "$out/native.log"

if [[ "$native_exit" -ne 0 ]]; then
  echo "Нативна перевірка етапу 9 завершилася з помилкою. Код завершення $native_exit." >&2
  exit 1
fi
grep -Fxq 'STAGE_09_PATCH_04_RESULT=PASS' "$out/native.log"
python3 test/stage09_patch04_audit.py "$out/native.log" > "$out/differential.log"
grep -Fxq 'STAGE_09_DIFFERENTIAL_RESULT=PASS' "$out/differential.log"
echo 'STAGE_09_NATIVE_GATE=PASS'
