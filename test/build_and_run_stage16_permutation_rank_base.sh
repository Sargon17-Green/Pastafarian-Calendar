#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"

mkdir -p build/stage16/native evidence/stage16
ev=evidence/stage16
parent='5b87c55b7eae9ad4332655145da714d4a21a2b00'

git rev-parse HEAD | tee "$ev/source-sha.txt"
git rev-parse HEAD^{tree} | tee "$ev/tree-sha.txt"
if [[ -n "${GITHUB_SHA:-}" ]]; then
  test "$(cat "$ev/source-sha.txt")" = "${GITHUB_SHA}"
fi
if [[ -n "${GITHUB_REF:-}" ]]; then
  test "${GITHUB_REF}" = 'refs/heads/Object-Pascal+Português'
fi
git merge-base --is-ancestor "$parent" HEAD
git diff --check "$parent" HEAD
git diff --quiet "$parent" HEAD -- src/PastafariCalendar.pas test/NormativeOracle.pas

expected_paths="$(printf '%s\n' \
  '.github/workflows/stage14-native-object-pascal.yml' \
  'DEVELOPMENT_STAGE.md' \
  'docs/STAGE16_INTENTIONAL_FAULT_20261204.md' \
  'docs/stage16_permutation_rank_base_oracle.py' \
  'test/Stage16SeededLegacy.pas' \
  'test/build_and_run_stage14_regressions.sh' \
  'test/build_and_run_stage16_permutation_rank_base.sh' \
  'test/stage16_permutation_rank_base_probe.pas' | LC_ALL=C sort)"
actual_paths="$(git diff --name-only "$parent" HEAD | LC_ALL=C sort)"
test "$actual_paths" = "$expected_paths"

printf 'NORMATIVE_ORACLE_BLOB=%s\n' "$(git rev-parse HEAD:test/NormativeOracle.pas)" | tee "$ev/normative-oracle-blob.txt"
test "$(git rev-parse HEAD:test/NormativeOracle.pas)" = 'cccddafdf05bc2eb409b060e6f873331b9e24d49'
printf 'PRODUCTION_BLOB=%s\n' "$(git rev-parse HEAD:src/PastafariCalendar.pas)" | tee "$ev/production-blob.txt"
test "$(git rev-parse HEAD:src/PastafariCalendar.pas)" = '57319ab6de999f3c522121d6e67c1fe40cfe3429'
printf 'PREFLIGHT_BLOB=%s\n' "$(git rev-parse HEAD:docs/stage16_permutation_rank_base_preflight.js)" | tee "$ev/preflight-blob.txt"
test "$(git rev-parse HEAD:docs/stage16_permutation_rank_base_preflight.js)" = '9ecba84825c274959ed815cf6c495c38afc77f9f'

fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = '3.2.2'
python3 --version | tee "$ev/python-version.txt"
python3 -m py_compile docs/stage16_permutation_rank_base_oracle.py
ulimit -v 1048576

timeout 45s python3 docs/stage16_permutation_rank_base_oracle.py self-test | tee "$ev/oracle-self-test.txt"
timeout 90s python3 docs/stage16_permutation_rank_base_oracle.py generate "$ev" | tee "$ev/oracle-generation.txt"

timeout 90s fpc -B -Mobjfpc -Sh -Cr -Co \
  -Fu"$PWD/src" -Fu"$PWD/test" \
  -FU"$PWD/build/stage16/native" -FE"$PWD/build/stage16/native" \
  test/stage16_permutation_rank_base_probe.pas 2>&1 | tee "$ev/compile.log"

set +e
timeout 120s build/stage16/native/stage16_permutation_rank_base_probe \
  "$ev/native_rank.tsv" "$ev/native_drop.tsv" "$ev/invalid-checks.txt" \
  > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 1
test ! -s "$ev/native.stderr"
grep -Fx 'rows=720 normative=720 control=720 seeded_red=719 seeded_match=0 range_reject=1 drop_mappings=6480 invalid=8/8 unexpected=0' "$ev/native.stdout"

timeout 90s python3 docs/stage16_permutation_rank_base_oracle.py verify "$ev" | tee "$ev/summary.txt"
grep -Fx '720 rank rows; 720 normative GREEN; 720 corrected-control GREEN; 719 seeded RED; 0 seeded MATCH; 1 rank-720 rejection; 6480 signed/large drop mappings exact; 6 anchors exact; 8/8 invalid inputs rejected; 0 unexpected' "$ev/summary.txt"

(
  cd "$ev"
  find . -maxdepth 1 -type f ! -name 'manifest.sha256' ! -name 'sha256.txt' -printf '%f\0' \
    | sort -z | xargs -0 sha256sum > manifest.sha256
  sha256sum -c manifest.sha256
  sha256sum manifest.sha256 > sha256.txt
)
cat "$ev/sha256.txt"
echo 'Stage16 Native differential complete; acceptance review remains required.'
