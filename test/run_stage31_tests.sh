#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="$RUNNER_TEMP/chapel-stage31-evidence"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Етап 31 докази мають бути поза робочим деревом." >&2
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
# Попередні етапи залишають журнали; непідконтрольні входи src/test заборонено.
git status --porcelain --untracked-files=all > "$out/worktree-status.txt"
git ls-files --others -- src test > "$out/untracked-inputs.txt"
if [[ -s "$out/untracked-inputs.txt" ]]; then
  echo "Етап 31 відхиляє непідконтрольні файли src/test." >&2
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
test "$(git rev-parse $languageBase:src/Discovery14LegacyWideSelector.chpl)" = 312ddf415952d4f9e067c407a03aae73c4d63519
test "$(git rev-parse HEAD:src/Discovery14LegacyWideSelector.chpl)" = 733d80f10f75c345c4fb634f1a0d61e3c58aa1c2
test "$(git rev-parse $languageBase:test/stage28_discovery14_tests.chpl)" = 406a083cd0314758192611adca2cb603314efb97
test "$(git rev-parse HEAD:test/stage28_discovery14_tests.chpl)" = 94da5ff75724a540a8c9a0abaa4aaf53e9330ae9
test "$(git rev-parse $languageBase:test/stage28_discovery14_audit.py)" = 363972ceff7ea4848067db6a352bfff5d96396aa
test "$(git rev-parse HEAD:test/stage28_discovery14_audit.py)" = de7f20868f07bd61c5292677c3f51c6e0a5cf676
test "$(git rev-parse HEAD:src/Patch14WideSelector.chpl)" = c24d266ac8a606c1fa7e4b57751f188059e83c65
test "$(git rev-parse HEAD:test/stage29_patch14_tests.chpl)" = f043d693c3be3918fff9f572a29539e5baf0f6da
test "$(git rev-parse HEAD:test/stage29_patch14_audit.py)" = 77ff683bd61a716d45bd326d48c3756f39732176
test "$(git rev-parse HEAD:src/Discovery15LegacyGateQuestion.chpl)" = 9b6a5b9d44753cd61e3f72036718cb02c10c7690
test "$(git rev-parse HEAD:test/stage30_discovery15_tests.chpl)" = 8995afe5b8b8f9bd6c5c88cdedc719348109d8a7
test "$(git rev-parse HEAD:test/stage30_discovery15_audit.py)" = 704ef7b31198010f5700f9fa15dbc10070b47774
test "$(git rev-parse $languageBase:test/run_stage30_tests.sh)" = 3f8f6a6c2d12034aae3b077e50e44169aad4214e
test "$(git rev-parse HEAD:test/run_stage30_tests.sh)" = 35351756807201c40aeba21687670496b9713add
echo 'STAGE_31_SOURCE_ISOLATION=PASS' >> "$out/verify.log"
chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"
ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
timeout --kill-after=10s 240s chpl -M src -M test test/stage31_patch15_tests.chpl -o "$scratch/stage31" > "$out/compile.log" 2>&1
set +e
timeout --kill-after=5s 120s "$scratch/stage31" > "$out/native.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/native.exit"
test "$rc" -eq 0
test "$(grep -Fxc 'STAGE_31_PATCH15_GREEN' "$out/native.log")" -eq 1
printf 'NATIVE_EXIT=0\n' >> "$out/native.log"
python3 -B test/stage31_patch15_audit.py "$out/native.log" > "$out/differential.log"
grep -Fxq 'STAGE_31_DIFFERENTIAL_RESULT=PASS' "$out/differential.log"
echo 'STAGE_31_NATIVE_GATE=PASS'
