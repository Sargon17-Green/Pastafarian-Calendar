#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage12/native evidence/stage12
ev=evidence/stage12
git rev-parse HEAD > "$ev/source-sha.txt"
git rev-parse HEAD^{tree} > "$ev/tree-sha.txt"
if [[ -n "${GITHUB_SHA:-}" ]]; then test "$(cat "$ev/source-sha.txt")" = "$GITHUB_SHA"; fi
fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = 3.2.2
python3 --version | tee "$ev/python-version.txt"
ulimit -v 1048576
oracle=docs/stage12_prior_history_oracle.py
timeout 30s python3 "$oracle" generate "$ev/expected.tsv"
timeout 90s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -FU"$PWD/build/stage12/native" -FE"$PWD/build/stage12/native" test/stage12_prior_history_probe.pas 2>&1 | tee "$ev/compile.log"
set +e
timeout 300s build/stage12/native/stage12_prior_history_probe "$ev/expected.tsv" > "$ev/observed.tsv" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 1
test ! -s "$ev/native.stderr"
timeout 30s python3 "$oracle" verify "$ev/expected.tsv" "$ev/observed.tsv" > "$ev/classification.tsv" 2> "$ev/summary.txt"
grep -Fx '144 pairs; 432 SEEDED_RED; 19440 MATCH; 0 unexpected' "$ev/summary.txt"
(cd "$ev" && sha256sum source-sha.txt tree-sha.txt fpc-version.txt python-version.txt expected.tsv compile.log observed.tsv native.stderr native-exit.txt classification.tsv summary.txt > sha256.txt)
cat "$ev/sha256.txt"
echo 'Stage12 harness complete; independent acceptance review still required.'
