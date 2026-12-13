#!/usr/bin/env bash
set -euo pipefail
base=6c2ce8dab19ae668ac18854610e70fa210eaca4d
test "$#" -eq 2 || { echo 'Запускайте командою bash test/run_discovery03_distance_qa.sh SOURCE_SHA EVIDENCE_DIR' >&2; exit 2; }
expected="$1"
out="$(realpath -m "$2")"
root="$(git rev-parse --show-toplevel)"
cd "$root"
test "$(git rev-parse HEAD)" = "$expected"
test "$expected" != "$base"
git merge-base --is-ancestor "$base" "$expected"
git diff --exit-code
git diff --cached --exit-code
# Зміни дозволено лише в шести перелічених файлах дослідження, перевірки та маршрутизації.
actual="$(git diff --name-only "$base" "$expected" | LC_ALL=C sort)"
allowed="$(printf '%s\n' .github/workflows/canonical-names-lock.yml .github/workflows/chapel-discovery03-distance-qa.yml research/DISCOVERY03_DISTANCE_QA.md test/discovery03_distance_audit.py test/discovery03_distance_qa.chpl test/run_discovery03_distance_qa.sh | LC_ALL=C sort)"
test "$actual" = "$allowed"
case "$out/" in "$root/"*) echo 'Зберігайте докази за межами робочого дерева.' >&2; exit 2;; esac
mkdir -p "$out"
test -z "$(ls -A "$out")"
scratch="$(mktemp -d)"
finish() {
  rc=$?
  trap - EXIT
  rm -rf -- "$scratch" || rc=1
  printf '%s\n' "$rc" > "$out/exit.txt"
  (cd "$out"; find . -maxdepth 1 -type f ! -name manifest.sha256 -print0 | sort -z | xargs -0 sha256sum > manifest.sha256) || exit 1
  exit "$rc"
}
trap finish EXIT
printf 'SOURCE_HEAD=%s\nSOURCE_TREE=%s\nBASE=%s\n' "$expected" "$(git rev-parse HEAD^{tree})" "$base" > "$out/source.txt"
git diff --name-status "$base" "$expected" >> "$out/source.txt"
while read -r digest path; do
  test -n "$digest" || continue
  printf '%s  %s\n' "$digest" "$path"
  test "$(git cat-file blob "HEAD:$path" | sha256sum | cut -d' ' -f1)" = "$digest"
done < CANONICAL_NAMES_LOCK.sha256 > "$out/verify.log"
echo 'CANONICAL_NAMES_LOCK=PASS' >> "$out/verify.log"
git archive "$expected" | tar -xf - -C "$scratch"
cd "$scratch"
chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"
ulimit -v 4194304
export CHPL_RT_NUM_THREADS_PER_LOCALE=2
timeout --kill-after=10s 240s chpl -M src -M test test/discovery03_distance_qa.chpl -o distance-qa > "$out/compile.log" 2>&1
timeout --kill-after=10s 60s ./distance-qa > "$out/native.log" 2> "$out/native.stderr"
python3 test/discovery03_distance_audit.py "$out/native.log" | tee "$out/differential.log"
counts=(51 27 115 48 77)
markers=(STAGE_01_RESULT STAGE_02_DISCOVERY_01_RESULT STAGE_03_PATCH_01_RESULT STAGE_04_DISCOVERY_02_RESULT STAGE_05_PATCH_02_RESULT)
for i in 0 1 2 3 4; do
  stage=$(printf '%02d' "$((i+1))")
  timeout --kill-after=10s 600s bash "test/run_stage$(printf '%02d' "$((i+1))")_tests.sh" > "$out/stage$stage.log" 2>&1
  grep -Fxq "Перевірок: $((counts[i])); помилок: 0." "$out/stage$stage.log"
  grep -Fxq "${markers[i]}=PASS" "$out/stage$stage.log"
done
echo 'REGRESSION=318/318; RESEARCH_ONLY; STAGE6_NOT_OPENED' | tee "$out/regression.txt"
