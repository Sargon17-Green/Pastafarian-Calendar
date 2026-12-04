#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage18/native evidence/stage18
ev=evidence/stage18
parent='7e96f6132759b6390fdff67ac2bfdbeab9d212e9'

git rev-parse HEAD | tee "$ev/source-sha.txt"
git rev-parse HEAD^{tree} | tee "$ev/tree-sha.txt"
if [[ -n "${GITHUB_SHA:-}" ]]; then test "$(cat "$ev/source-sha.txt")" = "$GITHUB_SHA"; fi
if [[ -n "${GITHUB_REF:-}" ]]; then test "$GITHUB_REF" = 'refs/heads/Object-Pascal+Português'; fi
git merge-base --is-ancestor "$parent" HEAD
git diff --check "$parent" HEAD

expected_paths="$(printf '%s\n' \
  '.github/workflows/stage18-native-object-pascal.yml' \
  'docs/STAGE18_DISCOVERY09_POSITION_BOWL_ID_20261204.md' \
  'docs/stage18_position_bowl_id_oracle.py' \
  'test/Stage18SeededLegacy.pas' \
  'test/build_and_run_stage18_position_bowl_id.sh' \
  'test/stage18_position_bowl_id_probe.pas' | LC_ALL=C sort)"
actual_paths="$(git diff --name-only "$parent" HEAD | LC_ALL=C sort)"
test "$actual_paths" = "$expected_paths"

test "$(git rev-parse "$parent:src/PastafariCalendar.pas")" = '81cd25f5af1d8c4dd52eb914daed18f43f0eae2f'
test "$(git rev-parse "$parent:test/stage17_permutation_rank_base_probe.pas")" = '3371466c07e5dfabc48d56c7d754d1931e89c74e'
test "$(git rev-parse "$parent:docs/stage17_permutation_rank_base_oracle.py")" = '85e52c03f53172e66d6dbd58357b5dc1858eb145'
test "$(git rev-parse "$parent:docs/STAGE17_PATCH08_PERMUTATION_RANK_BASE_20261204.md")" = '1058624319cf1768ca27b86a79e529b524c9769a'
git diff --quiet "$parent" -- src/PastafariCalendar.pas src/BigInt.pas \
  test/NormativeOracle.pas CANONICAL_NAMES_LOCK.sha256 src/SourceLanguageCatalog.pas \
  test/stage17_permutation_rank_base_probe.pas docs/stage17_permutation_rank_base_oracle.py

fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = '3.2.2'
python3 --version | tee "$ev/python-version.txt"
python3 -m py_compile docs/stage18_position_bowl_id_oracle.py
ulimit -v 1048576
ulimit -t 180

timeout 45s python3 docs/stage18_position_bowl_id_oracle.py self-test | tee "$ev/oracle-self-test.txt"
timeout 90s python3 docs/stage18_position_bowl_id_oracle.py generate "$ev" | tee "$ev/oracle-generation.txt"
timeout 90s fpc -B -Mobjfpc -Sh -Cr -Co \
  -Fu"$PWD/src" -Fu"$PWD/test" \
  -FU"$PWD/build/stage18/native" -FE"$PWD/build/stage18/native" \
  test/stage18_position_bowl_id_probe.pas 2>&1 | tee "$ev/compile.log"
set +e
timeout 120s build/stage18/native/stage18_position_bowl_id_probe \
  "$ev/native.tsv" "$ev/invalid-checks.txt" \
  > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 1
test ! -s "$ev/native.stderr"
grep -Fx 'drop_values=6480 permutations=720 query_cases=38880 seeded_red=32400 seeded_match=6480 invalid=4/4 unexpected=0' "$ev/native.stdout"
timeout 90s python3 docs/stage18_position_bowl_id_oracle.py verify "$ev" | tee "$ev/summary.txt"
grep -Fx '6480/6480 live drop values; 38880/38880 bowl-ID queries exact; 32400 seeded RED; 6480 seeded MATCH; 5400 RED + 1080 MATCH per ID; 4/4 invalid boundaries rejected; 0 unexpected' "$ev/summary.txt"

(
  cd "$ev"
  find . -type f ! -name 'manifest.sha256' ! -name 'sha256.txt' -printf '%P\0' \
    | sort -z | xargs -0 sha256sum > manifest.sha256
  sha256sum -c manifest.sha256
  sha256sum manifest.sha256 > sha256.txt
)
cat "$ev/sha256.txt"
echo 'Stage18 DISCOVERY09 Native expected-RED and live Stage17 production order path complete.'
