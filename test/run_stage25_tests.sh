#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="$RUNNER_TEMP/chapel-stage25-evidence"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Докази етапу 25 мають бути поза робочим деревом." >&2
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

if grep -Fq 'use NormativeOracle' src/MonsterBootstrap.chpl src/LegacyPostStir12.chpl src/Discovery12FixedSuccessor.chpl src/Patch12LatchedSuccessor.chpl; then
  exit 1
fi
grep -Fq 'ctx.patch11OrderAt46Latch = ctx.discovery11OrderAtDrop46;' src/MonsterBootstrap.chpl
grep -Fq 'ctx.patch11QueryOrder = ctx.patch11OrderAt46Latch;' src/MonsterBootstrap.chpl
grep -Fq 'ctx.patch11LatchWriteCount = 1;' src/MonsterBootstrap.chpl
[[ "$(grep -Fc 'ctx.patch11OrderAt46Latch =' src/MonsterBootstrap.chpl)" -eq 1 ]]
latch_line="$(grep -nF 'ctx.patch11OrderAt46Latch = ctx.discovery11OrderAtDrop46;' src/MonsterBootstrap.chpl | cut -d: -f1)"
post_line="$(grep -nF 'const post = legacyPostStir12(ctx.discovery11PrePostStirBowls);' src/MonsterBootstrap.chpl | tail -n1 | cut -d: -f1)"
test "$latch_line" -lt "$post_line"
echo 'STAGE_25_LATCH_BEFORE_POSTSTIR_STATIC=PASS' >> "$out/verify.log"

# Історичний і локалізований входи мають окремі обов’язкові контрольні суми.
languageBase=765503bcdc4d4d4194c410be8424ef55a45d362f
git merge-base --is-ancestor "$languageBase" HEAD
test "$(git rev-parse "$languageBase:src")" = 716a5bddc8154fea2a550a26b7f67cdddade9dde
test "$(git rev-parse HEAD:src)" = 0c5e7fecb79261ed4606852577c914aafc953691
test "$(git rev-parse $languageBase:src/MonsterBootstrap.chpl)" = 2e4ede4e9b99786f9144a85cd7d5fcc73434af83
test "$(git rev-parse HEAD:src/MonsterBootstrap.chpl)" = c6b9179f7d00bee01e39e18bc423c9e0f43dbba1
test "$(git rev-parse $languageBase:src/LegacyPostStir12.chpl)" = 4d1a03d613c66be67e630141f706278a9035f9d1
test "$(git rev-parse HEAD:src/LegacyPostStir12.chpl)" = a944960579679173fe39d4d78d08e6dceac3f439
grep -Fq 'result.prior = makePatch11Context(c, t);' src/Discovery12FixedSuccessor.chpl
grep -Fq 'result.actualSuccessors[queriedId] = legacyFixedIdSuccessor(queriedId);' src/Discovery12FixedSuccessor.chpl
test "$(git rev-parse $languageBase:src/Discovery12FixedSuccessor.chpl)" = 512f684b087a987a89b41a60f685e66060b88581
test "$(git rev-parse HEAD:src/Discovery12FixedSuccessor.chpl)" = 11d63f902ef833435c600f33a76ecc340f1ca01d
grep -Fq 'result.scar = makeDiscovery12Context(c, t);' src/Patch12LatchedSuccessor.chpl
grep -Fq 'result.actualSuccessors[queriedId] = latchedCircularSuccessor(result.scar.prior.patch11OrderAt46Latch, queriedId);' src/Patch12LatchedSuccessor.chpl
echo 'STAGE_25_SOURCE_ISOLATION=PASS' >> "$out/verify.log"

chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"

ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
timeout --kill-after=10s 240s \
  chpl -M src -M test test/stage25_patch12_tests.chpl \
  -o "$scratch/stage25-patch12" > "$out/compile.log" 2>&1

set +e
timeout --kill-after=10s 120s "$scratch/stage25-patch12" \
  > "$out/native.log" 2>&1
native_exit=$?
set -e
printf 'NATIVE_EXIT=%s\n' "$native_exit" >> "$out/native.log"

if [[ "$native_exit" -ne 0 ]]; then
  echo "Очікуваний код завершення нативної перевірки Patch12 на етапі 25 дорівнює 0. Отримано $native_exit." >&2
  exit 1
fi
grep -Fxq 'STAGE_25_PATCH12_GREEN=CONFIRMED' "$out/native.log"
python3 -B test/stage25_patch12_audit.py "$out/native.log" > "$out/differential.log"
grep -Fxq 'STAGE_25_DIFFERENTIAL_RESULT=PASS' "$out/differential.log"
echo 'STAGE_25_NATIVE_GATE=PASS'
