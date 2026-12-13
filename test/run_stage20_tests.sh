#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="${1:-${RUNNER_TEMP:-$(dirname "$root")}/chapel-stage20-evidence}"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Докази етапу 20 мають бути поза робочим деревом." >&2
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

if grep -Fq 'use NormativeOracle' src/MonsterBootstrap.chpl src/LegacyBowlStir.chpl; then
  exit 1
fi
grep -Fq 'working[id] = save(' src/LegacyBowlStir.chpl
grep -Fq 'legacyInPlaceBowlUpdateWrong(ctx.patch07InputIndex' src/MonsterBootstrap.chpl
grep -Fq 'ctx.patch09Pours,' src/MonsterBootstrap.chpl
if grep -Eq 'vaultOld|pending|snapshotBowlUpdatePatched|commitAfterSix' src/LegacyBowlStir.chpl; then
  exit 1
fi
echo 'STAGE_20_STATIC_ROUTE=PASS' >> "$out/verify.log"

chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"

ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
timeout --kill-after=10s 240s \
  chpl -M src -M test test/stage20_discovery10_tests.chpl \
  -o "$scratch/stage20-discovery10" > "$out/compile.log" 2>&1

set +e
timeout --kill-after=10s 60s "$scratch/stage20-discovery10" \
  > "$out/native.log" 2>&1
native_exit=$?
set -e
printf 'NATIVE_EXIT=%s\n' "$native_exit" >> "$out/native.log"

if [[ "$native_exit" -ne 1 ]]; then
  echo "Очікуваний код завершення нативної перевірки Discovery10 на етапі 20 дорівнює 1. Отримано $native_exit." >&2
  exit 1
fi
grep -Fxq 'STAGE_20_DISCOVERY10_EXPECTED_RED=CONFIRMED' "$out/native.log"
python3 -B test/stage20_discovery10_audit.py "$out/native.log" > "$out/differential.log"
grep -Fxq 'STAGE_20_DIFFERENTIAL_RESULT=PASS_EXPECTED_RED' "$out/differential.log"
echo 'STAGE_20_NATIVE_GATE=PASS_EXPECTED_RED'
