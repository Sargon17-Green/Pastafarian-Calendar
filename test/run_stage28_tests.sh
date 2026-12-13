#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="$RUNNER_TEMP/chapel-stage28-evidence"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Докази етапу 28 мають бути поза робочим деревом." >&2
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
# Перед етапом 1 сценарій перевіряє чистоту робочого дерева. Попередні етапи
# навмисно залишають виконувані файли й журнали в корені. Зберігаємо їх як докази.
# Зберігаємо перевірки відстежуваних файлів вище й відхиляємо невідстежувані входи компілятора й еталона.
git status --porcelain --untracked-files=all > "$out/worktree-status.txt"
git ls-files --others -- src test > "$out/untracked-inputs.txt"
if [[ -s "$out/untracked-inputs.txt" ]]; then
  echo "Етап 28 відхиляє невідстежувані файли у src/test." >&2
  cat "$out/untracked-inputs.txt" >&2
  exit 1
fi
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
test "$(git rev-parse $languageBase:src/Discovery13BiasedSelector.chpl)" = 9801d7b878f1402652737e12ed207881727fdb9f
test "$(git rev-parse HEAD:src/Discovery13BiasedSelector.chpl)" = 7ad6ae1c4cf090d2114278da897b11e5a3328722
test "$(git rev-parse $languageBase:src/Patch13UnbiasedSelector.chpl)" = 018f25431833f9b89ceee1236223dbed51cebae5
test "$(git rev-parse HEAD:src/Patch13UnbiasedSelector.chpl)" = db14d7eaeef2310f35d067c49ee8d752a30dd07e
test "$(git rev-parse $languageBase:test/stage27_patch13_tests.chpl)" = 320d81ded96a37d72c0b7a63a658c60d94f02bbc
test "$(git rev-parse HEAD:test/stage27_patch13_tests.chpl)" = b0d0be31247110fee47398e0d815e6f8b99a171f
test "$(git rev-parse $languageBase:test/stage27_patch13_audit.py)" = e7494cf3d60964fcce277f6e5c073648ad55869d
test "$(git rev-parse HEAD:test/stage27_patch13_audit.py)" = 0452df1790f4fc596f1c820f5023e1a6bed20bbd
if grep -Eq 'wideDetour|chooseRankWide|NormativeOracle' src/Discovery14LegacyWideSelector.chpl; then
  echo "На етапі 28 не можна додавати виправлення широкого вибору з Patch14." >&2
  exit 1
fi
grep -Fq 'if n <= M' src/Discovery14LegacyWideSelector.chpl
grep -Fq 'return patch13Pick(stream, n);' src/Discovery14LegacyWideSelector.chpl
echo 'STAGE_28_SOURCE_ISOLATION=PASS' >> "$out/verify.log"

chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"

ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
timeout --kill-after=10s 240s \
  chpl -M src -M test test/stage28_discovery14_tests.chpl \
  -o "$scratch/stage28-discovery14" > "$out/compile.log" 2>&1

: > "$out/native.log"
native_start=$SECONDS

for case_number in 1 2 3 4 5 6; do
  tmp="$scratch/short-$case_number.log"
  timeout --kill-after=1s 2s "$scratch/stage28-discovery14" short "$case_number" > "$tmp" 2>&1
  test "$(grep -c '^STAGE_28_SHORT|' "$tmp")" -eq 6
  test "$(grep -Fc 'STAGE_28_SHORT_CASE=PASS' "$tmp")" -eq 1
  cat "$tmp" >> "$out/native.log"
  if (( SECONDS - native_start >= 110 )); then
    echo "Сумарний час нативних перевірок етапу 28 перевищив 110 секунд." >&2
    exit 1
  fi
done

for case_number in 1 2 3 4 5 6; do
  for bowl_id in 1 2 3 4 5 6; do
    tmp="$scratch/wide-$case_number-$bowl_id.log"
    set +e
    timeout --kill-after=1s 2s "$scratch/stage28-discovery14" wide "$case_number" "$bowl_id" > "$tmp" 2>&1
    rc=$?
    set -e
    if [[ "$rc" -ne 1 ]]; then
      echo "Очікувалася відмова короткого вибору з кодом 1. Отримано $rc для $case_number/$bowl_id." >&2
      cat "$tmp" >&2
      exit 1
    fi
    test "$(grep -Fc 'STAGE_28_WIDE_ATTEMPT|' "$tmp")" -eq 1
    test "$(grep -Fc 'STAGE_28_WIDE_ROUTE=LEGACY_SHORT_REUSE' "$tmp")" -eq 1
    test "$(grep -Fc 'Invalid small selector input' "$tmp")" -eq 1
    if grep -Fq 'STAGE_28_UNEXPECTED_WIDE_RETURN' "$tmp"; then
      echo "Маршрут широкого вибору несподівано повернув результат." >&2
      exit 1
    fi
    cat "$tmp" >> "$out/native.log"
    printf 'STAGE_28_WIDE_REJECTION|%s|%s|exit=1|reason=INVALID_SMALL_SELECTOR_INPUT\n' \
      "$case_number" "$bowl_id" >> "$out/native.log"
    if (( SECONDS - native_start >= 110 )); then
      echo "Сумарний час нативних перевірок етапу 28 перевищив 110 секунд." >&2
      exit 1
    fi
  done
done

printf 'STAGE_28_DISCOVERY14_EXPECTED_RED=CONFIRMED\nNATIVE_EXIT=1_EXPECTED\n' >> "$out/native.log"
python3 -B test/stage28_discovery14_audit.py "$out/native.log" > "$out/differential.log"
grep -Fxq 'STAGE_28_DIFFERENTIAL_RESULT=PASS_EXPECTED_RED' "$out/differential.log"
echo 'STAGE_28_NATIVE_GATE=PASS_EXPECTED_RED'
