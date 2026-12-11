#!/usr/bin/env bash
set -euo pipefail
root="$(git rev-parse --show-toplevel)"
cd "$root"
out="$(realpath -m "$RUNNER_TEMP/chapel-stage38-evidence")"
case "$out/" in "$root/"*) exit 2;; esac
mkdir -p "$out"
test -z "$(ls -A "$out")"
scratch="$(mktemp -d)"
finish() {
  rc=$?
  trap - EXIT
  rm -rf -- "$scratch" || rc=1
  printf '%s\n' "$rc" > "$out/runner.exit"
  if ! (cd "$out"; find . -maxdepth 1 -type f ! -name manifest.sha256 -print0 |
    sort -z | xargs -0 sha256sum > manifest.sha256); then
    rc=1
    printf '1\n' > "$out/runner.exit"
  fi
  exit "$rc"
}
trap finish EXIT
printf 'SOURCE_HEAD=%s\nSOURCE_TREE=%s\nSOURCE_PARENT=%s\n' \
  "$(git rev-parse HEAD)" "$(git rev-parse HEAD^{tree})" "$(git rev-parse HEAD^)" > "$out/source.txt"
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test "$(git rev-parse HEAD^)" = 705cdd5693d542b618843d5aee0d884b104acf31
test "$(git rev-parse HEAD^^)" = a6b512e41d60bd9275fff3a7192969d33f5c9c48
git diff --exit-code
git diff --cached --exit-code
git diff --quiet 2ec399e531fcfbd1a7170dedd82c86bbed191166 HEAD -- src test/run_stage37_tests.sh test/stage37_discovery19_audit.py test/stage37_discovery19_tests.chpl test/run_checked_resource_gate.py CANONICAL_NAMES_LOCK.sha256
git status --porcelain --untracked-files=all > "$out/worktree-status.txt"
git ls-files --others -- src test docs .github > "$out/untracked-inputs.txt"
test ! -s "$out/untracked-inputs.txt"
test "$(git rev-parse HEAD:src/NormativeOracle.chpl)" = d04a3e4a1cb28cb02c5e7e85953645ffd131c572
test "$(git rev-parse HEAD:src/ExactMath.chpl)" = efb2c550b1f357b95e5c1a830018631cfdeb7452
test "$(git rev-parse HEAD:src/SourceLanguageCatalog.chpl)" = db904918fee34488fa5585afb9041a3f24808195
test "$(git rev-parse HEAD:test/run_checked_resource_gate.py)" = 2dc54015dfe1275564fb16be4eed0c413fb2dd4a
test "$(git rev-parse HEAD:test/fixtures/stage38_structure.log.gz)" = 60e43c42de33233e8b2154e1f8b52bde940151ca
while read -r expected path; do
  test -n "$expected" || continue
  actual="$(git cat-file blob "HEAD:$path" | sha256sum | cut -d' ' -f1)"
  test "$actual" = "$expected"
done < CANONICAL_NAMES_LOCK.sha256
echo 'STAGE_38_SOURCE_UNCHANGED=PASS' > "$out/verify.log"
export PYTHONDONTWRITEBYTECODE=1 CHPL_RT_NUM_THREADS_PER_LOCALE=2
ulimit -v 4194304
chpl --version > "$out/compiler.txt"
grep -Fq '2.10.0' "$out/compiler.txt"
snapshot=test/fixtures/stage38_structure.log.gz
catalog=src/SourceLanguageCatalog.chpl
gzip -dc "$snapshot" > "$out/frozen-structure.log"
printf '%s  %s\n' 9da170e68aa7992913ec478ce9bbc03e7f4d05f6df2a41f9b4090eb5ee1317c4 "$out/frozen-structure.log" | sha256sum -c -
timeout --kill-after=5s 30s python3 -B test/stage38_internal_boundaries_audit.py plan "$snapshot" "$catalog" > "$out/targets.txt" 2> "$out/plan.stderr"
mapfile -t targets < "$out/targets.txt"
test "${#targets[@]}" = 8
set +e
timeout --kill-after=10s 180s chpl -M src -M test test/stage38_internal_boundaries.chpl -o "$scratch/stage38" > "$out/compile.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/compile.exit"
test "$rc" = 0
failed=0
for d in "${targets[@]}"; do
  [[ "$d" =~ ^-[0-9]+$ ]] || exit 1
  set +e
  python3 -B test/run_checked_resource_gate.py --label "STAGE38_$d" --stdout "$out/api-$d.log" --seconds 300 --max-rss-kib 786432 -- "$scratch/stage38" "--target=$d" > "$out/resource-$d.log" 2>&1
  rc=$?
  set -e
  printf '%s\n' "$rc" > "$out/resource-$d.exit"
  if [[ "$rc" != 0 ]]; then failed=1; fi
done
test "$failed" = 0
set +e
timeout --kill-after=5s 30s python3 -B test/stage38_internal_boundaries_audit.py audit "$snapshot" "$catalog" "$out" > "$out/differential.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$out/audit.exit"
cat "$out/differential.log"
test "$rc" = 0
grep -Fxq 'STAGE_38_CALENDAR_DATE_DIFFERENTIAL=PASS|targets=8|fields=40' "$out/differential.log"
echo 'STAGE_38_NATIVE_GATE=PASS'
