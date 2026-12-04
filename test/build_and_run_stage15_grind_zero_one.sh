#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage15/native evidence/stage15
ev=evidence/stage15

git rev-parse HEAD | tee "$ev/source-sha.txt"
git rev-parse HEAD^{tree} | tee "$ev/tree-sha.txt"
if [[ -v GITHUB_SHA && -n "$GITHUB_SHA" ]]; then
  test "$(cat "$ev/source-sha.txt")" = "$GITHUB_SHA"
fi
printf 'ORACLE_BLOB=%s\n' "$(git rev-parse HEAD:docs/stage14_grind_zero_one_oracle.py)" | tee "$ev/oracle-blob.txt"
printf 'NORMATIVE_ORACLE_BLOB=%s\n' "$(git rev-parse HEAD:test/NormativeOracle.pas)" | tee "$ev/normative-oracle-blob.txt"
test "$(git rev-parse HEAD:test/NormativeOracle.pas)" = "cccddafdf05bc2eb409b060e6f873331b9e24d49"

test "$(git rev-parse HEAD:docs/stage14_grind_zero_one_oracle.py)" = "1f9e7cad5bfa7106dc6b645aec8ed757d9427293"
test "$(git rev-parse HEAD:test/Stage14SeededLegacy.pas)" = "44794aca4e139acc84d30b23d2c883d1942dc329"
test "$(git rev-parse HEAD:test/Stage14GrindSteps.pas)" = "c439a4b1948ab02cc346b716ebb753a40448f931"
git rev-parse HEAD:src/PastafariCalendar.pas | tee "$ev/production-blob.txt"
git rev-parse HEAD:test/Stage14SeededLegacy.pas | tee "$ev/legacy-blob.txt"
fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = "3.2.2"
python3 --version | tee "$ev/python-version.txt"
ulimit -v 1048576

timeout 45s python3 docs/stage14_grind_zero_one_oracle.py self-test | tee "$ev/oracle-self-test.txt"
timeout 90s python3 docs/stage14_grind_zero_one_oracle.py generate "$ev" | tee "$ev/oracle-generation.txt"
timeout 90s fpc -B -Mobjfpc -Sh -Cr -Co \
  -Fu"$PWD/src" -Fu"$PWD/test" \
  -FU"$PWD/build/stage15/native" -FE"$PWD/build/stage15/native" \
  test/stage15_grind_zero_one_probe.pas 2>&1 | tee "$ev/compile.log"

set +e
timeout 300s build/stage15/native/stage15_grind_zero_one_probe \
  "$ev/expected_steps.tsv" "$ev/expected_chains.tsv" \
  "$ev/native_steps.tsv" "$ev/native_chains.tsv" \
  "$ev/native_anchors.tsv" "$ev/negative-checks.txt" \
  > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/native.stderr"
grep -Fx 'rows=72864 pairs=144 chains=6624 canonical_anchors=9 invalid_steps=4/4' "$ev/native.stdout"

timeout 90s python3 docs/stage14_grind_zero_one_oracle.py verify "$ev" | tee "$ev/summary.txt"
grep -Fx '144 pairs; 72864 isolated steps; 6624 SEEDED_RED; 66240 MATCH; 6624 full-chain drops GREEN; 9 canonical anchors exact; 4/4 invalid steps rejected; 0 unexpected' "$ev/summary.txt"

(
  cd "$ev"
  find . -maxdepth 1 -type f ! -name 'manifest.sha256' ! -name 'sha256.txt' -printf '%f\0' \
    | sort -z | xargs -0 sha256sum > manifest.sha256
  sha256sum -c manifest.sha256
  sha256sum manifest.sha256 > sha256.txt
)
cat "$ev/sha256.txt"
echo 'Stage15 production patch harness complete; legacy RED retained; acceptance review remains required.'
