#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="$RUNNER_TEMP/chapel-stage26-evidence"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Докази етапу 26 мають бути поза робочим деревом." >&2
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

# Історичний і локалізований входи мають окремі обов’язкові контрольні суми.
languageBase=765503bcdc4d4d4194c410be8424ef55a45d362f
git merge-base --is-ancestor "$languageBase" HEAD
test "$(git rev-parse "$languageBase:src")" = 716a5bddc8154fea2a550a26b7f67cdddade9dde
test "$(git rev-parse HEAD:src)" = 0c5e7fecb79261ed4606852577c914aafc953691
test "$(git rev-parse HEAD:src/ExactMath.chpl)" = efb2c550b1f357b95e5c1a830018631cfdeb7452
test "$(git rev-parse $languageBase:src/MonsterBootstrap.chpl)" = 2e4ede4e9b99786f9144a85cd7d5fcc73434af83
test "$(git rev-parse HEAD:src/MonsterBootstrap.chpl)" = c6b9179f7d00bee01e39e18bc423c9e0f43dbba1
test "$(git rev-parse $languageBase:src/Patch12LatchedSuccessor.chpl)" = e1a1d1b41f63b3dc679f7cd68c39c4ec4e380c2c
test "$(git rev-parse HEAD:src/Patch12LatchedSuccessor.chpl)" = 501a4cec0ec6de302be7cd170e860dbb82247786
if grep -Eq 'use NormativeOracle|patchedSmallPick|wideDetour' src/Discovery13BiasedSelector.chpl; then exit 1; fi
grep -Fq 'return biasedLegacyPick(stream.first, n);' src/Discovery13BiasedSelector.chpl
echo 'STAGE_26_SOURCE_ISOLATION=PASS' >> "$out/verify.log"

chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"

ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
timeout --kill-after=10s 240s \
  chpl -M src -M test test/stage26_discovery13_tests.chpl \
  -o "$scratch/stage26-discovery13" > "$out/compile.log" 2>&1

set +e
timeout --kill-after=10s 120s "$scratch/stage26-discovery13" \
  > "$out/native.log" 2>&1
native_exit=$?
set -e
printf 'NATIVE_EXIT=%s\n' "$native_exit" >> "$out/native.log"

if [[ "$native_exit" -ne 1 ]]; then
  echo "Очікуваний код завершення нативної перевірки Discovery13 на етапі 26 дорівнює 1. Отримано $native_exit." >&2
  exit 1
fi
grep -Fxq 'STAGE_26_DISCOVERY13_EXPECTED_RED=CONFIRMED' "$out/native.log"
python3 -B test/stage26_discovery13_audit.py "$out/native.log" > "$out/differential.log"
grep -Fxq 'STAGE_26_DIFFERENTIAL_RESULT=PASS_EXPECTED_RED' "$out/differential.log"
echo 'STAGE_26_NATIVE_GATE=PASS'
