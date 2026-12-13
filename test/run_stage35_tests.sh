#!/usr/bin/env bash
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="$RUNNER_TEMP/chapel-stage35-evidence"
out="$(realpath -m "$out")"

case "$out/" in
  "$root/"*)
    echo "Докази етапу 35 мають бути поза робочим деревом." >&2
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
git status --porcelain --untracked-files=all > "$out/worktree-status.txt"
git ls-files --others -- src test docs .github > "$out/untracked-inputs.txt"
if [[ -s "$out/untracked-inputs.txt" ]]; then
  echo "Етап 35 відхиляє непідконтрольні файли коду або документації." >&2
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
test "$(git rev-parse $languageBase:src/NormativeOracle.chpl)" = d04a3e4a1cb28cb02c5e7e85953645ffd131c572
test "$(git rev-parse HEAD:src/NormativeOracle.chpl)" = f48d82e49c1161393c1f221f7731f38b1d921272
test "$(git rev-parse $languageBase:src/MonsterBootstrap.chpl)" = 2e4ede4e9b99786f9144a85cd7d5fcc73434af83
test "$(git rev-parse HEAD:src/MonsterBootstrap.chpl)" = c6b9179f7d00bee01e39e18bc423c9e0f43dbba1
test "$(git rev-parse $languageBase:src/Discovery13BiasedSelector.chpl)" = 9801d7b878f1402652737e12ed207881727fdb9f
test "$(git rev-parse HEAD:src/Discovery13BiasedSelector.chpl)" = 7ad6ae1c4cf090d2114278da897b11e5a3328722
test "$(git rev-parse $languageBase:src/Discovery14LegacyWideSelector.chpl)" = 312ddf415952d4f9e067c407a03aae73c4d63519
test "$(git rev-parse HEAD:src/Discovery14LegacyWideSelector.chpl)" = 733d80f10f75c345c4fb634f1a0d61e3c58aa1c2
test "$(git rev-parse $languageBase:src/Patch13UnbiasedSelector.chpl)" = 018f25431833f9b89ceee1236223dbed51cebae5
test "$(git rev-parse HEAD:src/Patch13UnbiasedSelector.chpl)" = db14d7eaeef2310f35d067c49ee8d752a30dd07e
test "$(git rev-parse HEAD:src/Patch14WideSelector.chpl)" = c24d266ac8a606c1fa7e4b57751f188059e83c65
test "$(git rev-parse HEAD:src/Discovery15LegacyGateQuestion.chpl)" = 9b6a5b9d44753cd61e3f72036718cb02c10c7690
test "$(git rev-parse HEAD:src/Patch15SignedGateQuestion.chpl)" = 7875d2ab49984ea5017e07e52f25eb4ce786be80
test "$(git rev-parse HEAD:test/stage30_discovery15_tests.chpl)" = 8995afe5b8b8f9bd6c5c88cdedc719348109d8a7
test "$(git rev-parse HEAD:test/stage30_discovery15_audit.py)" = 704ef7b31198010f5700f9fa15dbc10070b47774
test "$(git rev-parse $languageBase:test/run_stage30_tests.sh)" = 3f8f6a6c2d12034aae3b077e50e44169aad4214e
test "$(git rev-parse HEAD:test/run_stage30_tests.sh)" = 35351756807201c40aeba21687670496b9713add
test "$(git rev-parse HEAD:test/stage31_patch15_tests.chpl)" = 84dae7516ae7b9a1659eb5b2499ce88c019971a2
test "$(git rev-parse HEAD:test/stage31_patch15_audit.py)" = dbebf76c4b9e1c90222399c8e209b3dd86be1351
test "$(git rev-parse $languageBase:test/run_stage31_tests.sh)" = ac1a15196d64eb8492fe5c69f9f74aefec104d4e
test "$(git rev-parse HEAD:test/run_stage31_tests.sh)" = bbb47321de410a8642e1de242cee67932872f4fd
test "$(git rev-parse HEAD:docs/STAGE31_PATCH15_CONTRACT.md)" = dd268dcbd775580553f6c541361c3c3a1c1f5718

test "$(git rev-parse HEAD:src/Discovery16LegacyYearMaximum.chpl)" = 3956a54f9f6f58dee5b0a68b81a5a9c3e981fdfd
test "$(git rev-parse HEAD:test/stage32_discovery16_tests.chpl)" = 85d0913af659a012f722a4b59418d7b85a977597
test "$(git rev-parse $languageBase:test/run_stage32_tests.sh)" = adabf90dd187bee36ead51a26b3ac3fc9e06874c
test "$(git rev-parse HEAD:test/run_stage32_tests.sh)" = e53373f533f84a68dc791b305f95554715b3e474
test "$(git rev-parse $languageBase:docs/STAGE32_DISCOVERY16_CONTRACT.md)" = cbe19290236f27d923cf83b7f39e3be32711c0e0
test "$(git rev-parse HEAD:docs/STAGE32_DISCOVERY16_CONTRACT.md)" = 3d84f352224bcc8d1c8e04dbb3479d2ed996839d

test "$(git rev-parse HEAD:src/Patch16YearMaximum.chpl)" = 56a43166d3b9caf8b2e0463ebc99800cf219f9da
test "$(git rev-parse HEAD:test/stage33_patch16_tests.chpl)" = 9e613a7d580d3e3096998961ab643260c3a8c5a1
test "$(git rev-parse $languageBase:test/run_stage33_tests.sh)" = a471ca80afc50bc0c4645475680c9a2518bffb32
test "$(git rev-parse HEAD:test/run_stage33_tests.sh)" = fd0f3fc9b610d0b9e4d1ef7ff619fb70db33eb95
test "$(git rev-parse $languageBase:docs/STAGE33_PATCH16_CONTRACT.md)" = 219769425c502884ef6b50e847553e5929dbcaa9
test "$(git rev-parse HEAD:docs/STAGE33_PATCH16_CONTRACT.md)" = 8c58a441037f7ee8eabc5a356462a6e6d6fb30ea
test "$(git rev-parse HEAD:test/stage33_patch16_audit.py)" = 13b4623ec0ca48842b644cf2265f62acff673112

test "$(git rev-parse HEAD:src/Discovery17LegacyAnchorTie.chpl)" = ecf259542f9535eab0d39db85c398300212858f1
test "$(git rev-parse HEAD:test/stage34_discovery17_tests.chpl)" = 781e828eb1ba5f7ef196a7c8ea70b653e039ce6e
test "$(git rev-parse HEAD:test/stage34_discovery17_audit.py)" = 842d4fc02b741078722168cd7967af2787f3977e
test "$(git rev-parse $languageBase:test/run_stage34_tests.sh)" = d91f5f86cf807df71ad27e41c182017231abb25f
test "$(git rev-parse HEAD:test/run_stage34_tests.sh)" = ab9b3229d91ab87034ce265d60ee43b66a35dbfa
test "$(git rev-parse $languageBase:docs/STAGE34_DISCOVERY17_CONTRACT.md)" = 2448d1c8d12cf1f757ce5bfd616594bf11892fb7
test "$(git rev-parse HEAD:docs/STAGE34_DISCOVERY17_CONTRACT.md)" = 3948ac949b2e12cb9ac8a23c2dca2b3b671d6fc5

grep -Fq 'LEGACY_YEAR_MAX = 5781' src/Discovery16LegacyYearMaximum.chpl
grep -Fq 'REAL_YEAR_MAX_PATCH = 5778' src/Patch16YearMaximum.chpl
! grep -Fq 'NormativeOracle' src/Patch17AnchorTie.chpl
echo 'STAGE_35_SOURCE_ISOLATION=PASS' >> "$out/verify.log"

chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"
ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
timeout --kill-after=10s 240s chpl -M src -M test \
  test/stage35_patch17_tests.chpl -o "$scratch/stage35" \
  > "$out/compile.log" 2>&1

set +e
timeout --kill-after=5s 120s "$scratch/stage35" > "$out/native.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/native.exit"
test "$rc" -eq 0
test "$(grep -Fxc 'STAGE_35_PATCH17_GREEN' "$out/native.log")" -eq 1
timeout --kill-after=5s 30s python3 -B test/stage35_patch17_audit.py "$out/native.log" > "$out/differential.log" 2>&1
grep -Fxq 'STAGE_35_DIFFERENTIAL=PASS|cases=6|raw=10|ordered=30|permutations=120|permutation_rows=600|groups=2' "$out/differential.log"
echo 'STAGE_35_NATIVE_GATE=PASS'
