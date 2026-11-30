#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage13/native evidence/stage13
ev=evidence/stage13
git rev-parse HEAD > "$ev/source-sha.txt"
git rev-parse HEAD^{tree} > "$ev/tree-sha.txt"
if [[ -n "${GITHUB_SHA:-}" ]]; then
  test "$(cat "$ev/source-sha.txt")" = "$GITHUB_SHA"
fi
fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = 3.2.2
python3 --version | tee "$ev/python-version.txt"
ulimit -v 1048576
oracle=docs/stage13_prior_history_oracle.py
timeout 30s python3 "$oracle" generate "$ev/expected.tsv"
timeout 90s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage13/native" -FE"$PWD/build/stage13/native" test/stage13_prior_history_probe.pas 2>&1 | tee "$ev/compile.log"
set +e
timeout 300s build/stage13/native/stage13_prior_history_probe "$ev/expected.tsv" "$ev/production.tsv" "$ev/legacy.tsv" "$ev/negative-checks.txt" > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/native.stderr"
grep -Fx '3/3 invalid coordinates rejected by production and test-only legacy readers' "$ev/negative-checks.txt"
grep -Fx 'rows=19872 pairs=144 invalid_coordinates=3/3' "$ev/native.stdout"
timeout 30s python3 "$oracle" verify "$ev/expected.tsv" "$ev/production.tsv" "$ev/legacy.tsv" "$ev/classification.tsv" > "$ev/summary.txt"
grep -Fx '144 pairs; 19872 production GREEN; 432 SEEDED_RED; 19440 legacy MATCH; 0 unexpected' "$ev/summary.txt"
(cd "$ev" && sha256sum source-sha.txt tree-sha.txt fpc-version.txt python-version.txt expected.tsv compile.log native.stdout production.tsv legacy.tsv negative-checks.txt native.stderr native-exit.txt classification.tsv summary.txt > sha256.txt)
cat "$ev/sha256.txt"
echo 'Stage13 harness complete; independent acceptance review still required.'
