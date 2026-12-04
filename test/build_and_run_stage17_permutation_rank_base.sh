#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"

mkdir -p build/stage17/native evidence/stage17
ev=evidence/stage17
parent='66f1483c0397b01e64262c8e572b63326b14b39e'
git rev-parse HEAD | tee "$ev/source-sha.txt"
git rev-parse HEAD^{tree} | tee "$ev/tree-sha.txt"
if [[ -n "${GITHUB_SHA:-}" ]]; then test "$(cat "$ev/source-sha.txt")" = "$GITHUB_SHA"; fi
if [[ -n "${GITHUB_REF:-}" ]]; then test "$GITHUB_REF" = 'refs/heads/Object-Pascal+Português'; fi
git merge-base --is-ancestor "$parent" HEAD
git diff --check "$parent" HEAD

expected_paths="$(printf '%s\n' \
  '.github/workflows/stage14-native-object-pascal.yml' \
  'DEVELOPMENT_STAGE.md' \
  'docs/STAGE17_PATCH08_PERMUTATION_RANK_BASE_20261204.md' \
  'docs/stage17_permutation_rank_base_oracle.py' \
  'src/PastafariCalendar.pas' \
  'test/build_and_run_stage17_permutation_rank_base.sh' \
  'test/stage17_permutation_rank_base_probe.pas' | LC_ALL=C sort)"
actual_paths="$(git diff --name-only "$parent" HEAD | LC_ALL=C sort)"
test "$actual_paths" = "$expected_paths"

test "$(git rev-parse "$parent:src/PastafariCalendar.pas")" = '57319ab6de999f3c522121d6e67c1fe40cfe3429'
test "$(git rev-parse "$parent:test/NormativeOracle.pas")" = 'cccddafdf05bc2eb409b060e6f873331b9e24d49'
test "$(git rev-parse "$parent:test/Stage16SeededLegacy.pas")" = '21534e7d98f5baf76f1d847e24ba2f4221673a67'
test "$(git rev-parse "$parent:test/stage16_permutation_rank_base_probe.pas")" = 'b56746f9d7bd7d6ad655406323293274e81d96e9'
test "$(git rev-parse "$parent:docs/stage16_permutation_rank_base_oracle.py")" = 'cf05f3dc9e4cba1745c9f62b98addd062ba9abeb'
git diff --quiet "$parent" HEAD -- src/BigInt.pas test/NormativeOracle.pas \
  test/Stage16SeededLegacy.pas test/stage16_permutation_rank_base_probe.pas \
  docs/stage16_permutation_rank_base_oracle.py

fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = '3.2.2'
python3 --version | tee "$ev/python-version.txt"
python3 -m py_compile docs/stage17_permutation_rank_base_oracle.py docs/stage16_permutation_rank_base_oracle.py
ulimit -v 1048576
ulimit -t 180

timeout 45s python3 docs/stage17_permutation_rank_base_oracle.py self-test | tee "$ev/oracle-self-test.txt"
timeout 90s python3 docs/stage17_permutation_rank_base_oracle.py generate "$ev" | tee "$ev/oracle-generation.txt"
timeout 90s fpc -B -Mobjfpc -Sh -Cr -Co \
  -Fu"$PWD/src" -Fu"$PWD/test" \
  -FU"$PWD/build/stage17/native" -FE"$PWD/build/stage17/native" \
  test/stage17_permutation_rank_base_probe.pas 2>&1 | tee "$ev/compile.log"
set +e
timeout 120s build/stage17/native/stage17_permutation_rank_base_probe \
  "$ev/native_rank.tsv" "$ev/native_drop.tsv" "$ev/invalid-checks.txt" \
  > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/native.stderr"
grep -Fx 'ordinals=720 production=720 drop_value_ordinals=720 drop_mappings=6480 invalid=2/2 unexpected=0' "$ev/native.stdout"
timeout 90s python3 docs/stage17_permutation_rank_base_oracle.py verify "$ev" | tee "$ev/summary.txt"
grep -Fx '720/720 ordinal orders GREEN; 720/720 drop-value ordinal controls GREEN; 6480/6480 signed/large drop mappings exact; 2/2 invalid ordinals rejected; 6 anchors exact; 0 unexpected' "$ev/summary.txt"

# Revalidate the accepted Stage16 seeded-RED contract on this new source SHA.
reg="$ev/stage16-regression"
mkdir -p build/stage17/stage16-regression/native "$reg"
timeout 45s python3 docs/stage16_permutation_rank_base_oracle.py self-test | tee "$reg/oracle-self-test.txt"
timeout 90s python3 docs/stage16_permutation_rank_base_oracle.py generate "$reg" | tee "$reg/oracle-generation.txt"
timeout 90s fpc -B -Mobjfpc -Sh -Cr -Co \
  -Fu"$PWD/src" -Fu"$PWD/test" \
  -FU"$PWD/build/stage17/stage16-regression/native" \
  -FE"$PWD/build/stage17/stage16-regression/native" \
  test/stage16_permutation_rank_base_probe.pas 2>&1 | tee "$reg/compile.log"
set +e
timeout 120s build/stage17/stage16-regression/native/stage16_permutation_rank_base_probe \
  "$reg/native_rank.tsv" "$reg/native_drop.tsv" "$reg/invalid-checks.txt" \
  > "$reg/native.stdout" 2> "$reg/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$reg/native-exit.txt"
test "$rc" -eq 1
test ! -s "$reg/native.stderr"
grep -Fx 'rows=720 normative=720 control=720 seeded_red=719 seeded_match=0 range_reject=1 drop_mappings=6480 invalid=8/8 unexpected=0' "$reg/native.stdout"
timeout 90s python3 docs/stage16_permutation_rank_base_oracle.py verify "$reg" | tee "$reg/summary.txt"
grep -Fx '720 rank rows; 720 normative GREEN; 720 corrected-control GREEN; 719 seeded RED; 0 seeded MATCH; 1 rank-720 rejection; 6480 signed/large drop mappings exact; 6 anchors exact; 8/8 invalid inputs rejected; 0 unexpected' "$reg/summary.txt"

(
  cd "$ev"
  find . -type f ! -name 'manifest.sha256' ! -name 'sha256.txt' -printf '%P\0' \
    | sort -z | xargs -0 sha256sum > manifest.sha256
  sha256sum -c manifest.sha256
  sha256sum manifest.sha256 > sha256.txt
)
cat "$ev/sha256.txt"
echo 'Stage17 Native differential and Stage16 seeded-RED regression complete; acceptance review remains required.'
