#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage11/production build/stage11/legacy evidence/stage11
ev=evidence/stage11
git rev-parse HEAD > "$ev/source-sha.txt"
git rev-parse HEAD^{tree} > "$ev/tree-sha.txt"
if [[ -n "${GITHUB_SHA:-}" ]]; then
  test "$(cat "$ev/source-sha.txt")" = "$GITHUB_SHA"
fi
fpc -iV | tee "$ev/fpc-version.txt"
python3 --version | tee "$ev/python-version.txt"
oracle=docs/stage10_hidden_drop_order_oracle.py
timeout 30s python3 "$oracle" generate "$ev/expected.tsv"
timeout 90s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -FU"$PWD/build/stage11/production" -FE"$PWD/build/stage11/production" test/stage10_hidden_drop_order_probe.pas 2>&1 | tee "$ev/production-compile.log"
timeout 90s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage11/legacy" -FE"$PWD/build/stage11/legacy" test/stage11_hidden_drop_legacy_probe.pas 2>&1 | tee "$ev/legacy-compile.log"
set +e
timeout 120s build/stage11/production/stage10_hidden_drop_order_probe "$ev/expected.tsv" > "$ev/production.tsv" 2> "$ev/production.stderr"
prod=$?
timeout 120s build/stage11/legacy/stage11_hidden_drop_legacy_probe "$ev/expected.tsv" > "$ev/legacy.tsv" 2> "$ev/legacy.stderr"
legacy=$?
set -e
printf '%s\n' "$prod" | tee "$ev/production-exit.txt"
printf '%s\n' "$legacy" | tee "$ev/legacy-exit.txt"
test "$prod" -eq 0
test "$legacy" -eq 1
test ! -s "$ev/production.stderr"
test ! -s "$ev/legacy.stderr"
cmp "$ev/expected.tsv" "$ev/production.tsv"
timeout 30s python3 "$oracle" verify "$ev/expected.tsv" "$ev/legacy.tsv" > "$ev/legacy-comparison.tsv" 2> "$ev/legacy-summary.txt"
grep -Fx '100 pairs; 5600 trace MATCH; 600 SEEDED_RED slots; 100 slot MATCH; 0 unexpected' "$ev/legacy-summary.txt"
printf '%s\n' '100 pairs; 6300 normative GREEN; 600 isolated seeded RED; 5700 legacy MATCH; 0 unexpected' | tee "$ev/summary.txt"
(cd "$ev" && sha256sum expected.tsv production.tsv legacy.tsv legacy-comparison.tsv source-sha.txt tree-sha.txt production-exit.txt legacy-exit.txt summary.txt legacy-summary.txt fpc-version.txt python-version.txt production-compile.log legacy-compile.log production.stderr legacy.stderr > sha256.txt)
cat "$ev/sha256.txt"
echo 'Stage11 harness complete; independent acceptance review still required.'
