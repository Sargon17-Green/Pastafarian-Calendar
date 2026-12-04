#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage19/native build/stage19/stage18-regression/native evidence/stage19
ev=evidence/stage19

printf '%s\n' "$(git rev-parse HEAD)" | tee "$ev/source-sha.txt"
printf '%s\n' "$(git rev-parse HEAD^{tree})" | tee "$ev/tree-sha.txt"
printf '%s\n' 'REGRESSION_MODE=POST_STAGE21_COMPATIBILITY' | tee "$ev/regression-mode.txt"
git diff --check HEAD^ HEAD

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
echo 'Stage19 compatibility regression GREEN; Stage18 seeded-RED preserved.'
