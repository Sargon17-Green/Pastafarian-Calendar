#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage19/native build/stage19/stage18-regression/native evidence/stage19
ev=evidence/stage19
parent='b7fc4a5e574bd501f13028f3b44ec821828a265d'
git rev-parse HEAD | tee "$ev/source-sha.txt"
git rev-parse HEAD^{tree} | tee "$ev/tree-sha.txt"
if [[ -n "${GITHUB_SHA:-}" ]]; then test "$(cat "$ev/source-sha.txt")" = "$GITHUB_SHA"; fi
if [[ -n "${GITHUB_REF:-}" ]]; then test "$GITHUB_REF" = 'refs/heads/Object-Pascal+Português'; fi
git merge-base --is-ancestor "$parent" HEAD
git diff --check "$parent" HEAD
expected_paths="$(printf '%s\n' \
  '.github/workflows/stage14-native-object-pascal.yml' \
  '.github/workflows/stage19-native-object-pascal.yml' \
  'docs/STAGE19_PATCH09_POSITION_BOWL_ID_20261204.md' \
  'docs/stage19_position_bowl_id_oracle.py' \
  'src/PastafariCalendar.pas' \
  'test/build_and_run_stage19_position_bowl_id.sh' \
  'test/stage19_position_bowl_id_probe.pas' | LC_ALL=C sort)"
actual_paths="$(git diff --name-only "$parent" HEAD | LC_ALL=C sort)"
test "$actual_paths" = "$expected_paths"
test "$(git rev-parse "$parent:src/PastafariCalendar.pas")" = '81cd25f5af1d8c4dd52eb914daed18f43f0eae2f'
git diff --quiet "$parent" HEAD -- src/BigInt.pas test/NormativeOracle.pas \
  CANONICAL_NAMES_LOCK.sha256 src/SourceLanguageCatalog.pas \
  test/Stage18SeededLegacy.pas test/stage18_position_bowl_id_probe.pas \
  docs/stage18_position_bowl_id_oracle.py docs/STAGE18_DISCOVERY09_POSITION_BOWL_ID_20261204.md \
  test/stage17_permutation_rank_base_probe.pas docs/stage17_permutation_rank_base_oracle.py

fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = '3.2.2'
python3 --version | tee "$ev/python-version.txt"
python3 -m py_compile docs/stage19_position_bowl_id_oracle.py docs/stage18_position_bowl_id_oracle.py
ulimit -v 1048576
ulimit -t 180

timeout 45s python3 docs/stage19_position_bowl_id_oracle.py generate "$ev" | tee "$ev/oracle-generation.txt"
timeout 90s fpc -B -Mobjfpc -Sh -Cr -Co \
  -Fu"$PWD/src" -Fu"$PWD/test" \
  -FU"$PWD/build/stage19/native" -FE"$PWD/build/stage19/native" \
  test/stage19_position_bowl_id_probe.pas 2>&1 | tee "$ev/compile.log"
set +e
timeout 120s build/stage19/native/stage19_position_bowl_id_probe \
  "$ev/native_ordinal.tsv" "$ev/native.tsv" "$ev/invalid-checks.txt" \
  > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/native.stderr"
grep -Fx 'ordinals=720 drop_values=6480 query_cases=38880 production_rows=38880 seeded_red=32400 seeded_match=6480 invalid=4/4 unexpected=0' "$ev/native.stdout"
timeout 90s python3 docs/stage19_position_bowl_id_oracle.py verify "$ev" | tee "$ev/summary.txt"

# Stage18 expected-RED is retained as a regression on this PATCH09 SHA.
reg="$ev/stage18-regression"
mkdir -p "$reg"
timeout 45s python3 docs/stage18_position_bowl_id_oracle.py self-test | tee "$reg/oracle-self-test.txt"
timeout 90s python3 docs/stage18_position_bowl_id_oracle.py generate "$reg" | tee "$reg/oracle-generation.txt"
timeout 90s fpc -B -Mobjfpc -Sh -Cr -Co \
  -Fu"$PWD/src" -Fu"$PWD/test" \
  -FU"$PWD/build/stage19/stage18-regression/native" \
  -FE"$PWD/build/stage19/stage18-regression/native" \
  test/stage18_position_bowl_id_probe.pas 2>&1 | tee "$reg/compile.log"
set +e
timeout 120s build/stage19/stage18-regression/native/stage18_position_bowl_id_probe \
  "$reg/native.tsv" "$reg/invalid-checks.txt" \
  > "$reg/native.stdout" 2> "$reg/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$reg/native-exit.txt"
test "$rc" -eq 1
test ! -s "$reg/native.stderr"
grep -Fx 'drop_values=6480 permutations=720 query_cases=38880 seeded_red=32400 seeded_match=6480 invalid=4/4 unexpected=0' "$reg/native.stdout"
timeout 90s python3 docs/stage18_position_bowl_id_oracle.py verify "$reg" | tee "$reg/summary.txt"

(
 cd "$ev"
 find . -type f ! -name 'manifest.sha256' ! -name 'sha256.txt' -printf '%P\0' | sort -z | xargs -0 sha256sum > manifest.sha256
 sha256sum -c manifest.sha256
 sha256sum manifest.sha256 > sha256.txt
)
cat "$ev/sha256.txt"
echo 'Stage19 PATCH09 production GREEN and Stage18 seeded-RED regression complete.'
