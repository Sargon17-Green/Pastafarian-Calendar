#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
q=qa/int02-free-semantics
mkdir -p proof
cp "$q"/{run.sh,probe.cob,check.py} qa/int02-perf-diagnostic/profile.c qa/int02-cache-snapshot/allocation_probe_support.c proof/
printf '%s\n' "$GITHUB_SHA" "$GITHUB_RUN_ID" "$GITHUB_RUN_ATTEMPT" > proof/identity.txt
test "$GITHUB_RUN_ATTEMPT" = 1
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test "$(git rev-parse HEAD^)" = e635385a7caff1bcd875887d8345e0f3a61441a7
git diff --exit-code HEAD^ HEAD -- src qa/int02-cache-snapshot qa/int02-max-legal qa/int02-perf-diagnostic qa/int02-free-forward .github/approvals
limit() {
    /usr/bin/prlimit --cpu=55:60 --as=805306368:805306368 -- timeout --kill-after=5s 85s "$@"
}
limit bash -c 'ulimit -St; ulimit -Ht; ulimit -Sv; ulimit -Hv' > proof/limits.txt
printf '55\n60\n786432\n786432\n' | diff - proof/limits.txt
limit python3 "$q/check.py" prepare | tee proof/selftest.txt
limit python3 qa/int02-perf-diagnostic/generate.py | tee proof/diag.txt
limit python3 qa/int02-free-forward/generate.py | tee proof/candidate-source.txt
cp build/diag-bigint.cob build/free-forward-bigint.cob proof/
sha256sum --check <<'END'
4457407e7c48075e317a079bfbb42bbeafb41d9fda63354eb1c9ebe7106ed880  proof/expected.json
6d57c88f135fc34025dedc8f4378e98d64701c399be22f4b966a32e3d366a4da  proof/diag-bigint.cob
214214ab23f0e6a970d505c4fec3d1c12d7eb76edaa3455c25b14d5c076e0d7f  proof/free-forward-bigint.cob
4e8b6bb1e3741e482ca630151c04ee4ea332e1299a5eefa5a5a54c3347d9a929  proof/profile.c
899b294d51cc12fd11b67cfbc46590c33a35f9bd1f0bf5b4c7540997f8112688  proof/allocation_probe_support.c
END
cobc --version | tee proof/compiler.log
grep -F 'cobc (GnuCOBOL) 3.1.2.0' proof/compiler.log
limit gcc -std=c11 -Wall -Wextra -Werror -O2 -c proof/profile.c -o build/profile.o
limit gcc -std=c11 -Wall -Wextra -Werror -O2 -c proof/allocation_probe_support.c -o build/support.o
compile_service() {
    limit cobc -std=default -free -Wall -Wextra -Wno-terminator -Wstrict-typing -Wcall-params -Wlinkage -Wtruncate -Werror -x -o "proof/$1" proof/probe.cob "proof/$2" build/profile.o build/support.o 2>&1 | tee "proof/$1.compile"
}
compile_service baseline diag-bigint.cob
compile_service candidate free-forward-bigint.cob
for variant in baseline candidate; do
    rc=0
    limit /usr/bin/time -v -o "proof/$variant.time" "./proof/$variant" > "proof/$variant.log" 2> "proof/$variant.err" || rc=$?
    echo "$rc" > "proof/$variant.exit"
    test "$rc" = 0
    limit python3 "$q/check.py" "$variant" | tee "proof/$variant.json"
done
