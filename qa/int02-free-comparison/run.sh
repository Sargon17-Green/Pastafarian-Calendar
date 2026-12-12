#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
export PYTHONDONTWRITEBYTECODE=1
q=qa/int02-free-comparison
mkdir -p proof
cp "$q"/{run.sh,prepare.py,compare.py,cache.py} qa/int02-free-semantics/check.py qa/int02-perf-diagnostic/profile.c qa/int02-cache-snapshot/allocation_probe_support.c proof/
printf '%s\n' "$GITHUB_SHA" "$GITHUB_RUN_ID" "$GITHUB_RUN_ATTEMPT" > proof/identity.txt
test "$GITHUB_RUN_ATTEMPT" = 1
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test "$(git rev-parse HEAD^)" = b755cc781f9e9c1e7ebf3515f166ca4b6a5ffea3
git diff --exit-code HEAD^ HEAD -- src qa/int02-cache-snapshot qa/int02-max-legal qa/int02-perf-diagnostic qa/int02-free-forward qa/int02-free-semantics .github/approvals
limit() {
    /usr/bin/prlimit --cpu=55:60 --as=805306368:805306368 -- timeout --kill-after=5s 85s "$@"
}
limit bash -c 'ulimit -St; ulimit -Ht; ulimit -Sv; ulimit -Hv' > proof/limits.txt
printf '55\n60\n786432\n786432\n' | diff - proof/limits.txt
limit python3 qa/int02-perf-diagnostic/generate.py | tee proof/diag.txt
limit python3 qa/int02-free-forward/generate.py | tee proof/candidate-source.txt
cp build/diag-bigint.cob build/free-forward-bigint.cob build/diag-rank.cob proof/
limit python3 "$q/prepare.py" | tee proof/prepare.txt
sha256sum --check <<'END'
ab67dd0d502464ef82273e51ce546bb2ae8911e34a7578c436823bf53a0b7709  proof/expected.json
06487a9d71007da3d26ddd5cce436e4721b522acfac78f625dd5267f4e5bbc5d  proof/paired.cob
aabaa5977f76f019defe1f36b15a0e5d784b67022c878e94fb661a0607999a59  proof/diag-rank.cob
69f64e9d71fc74f13f9e305ba8185ab8ce120404e7daf59da665ad8552db5855  proof/check.py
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
    limit cobc -std=default -free -Wall -Wextra -Wno-terminator -Wstrict-typing -Wcall-params -Wlinkage -Wtruncate -Werror -x -o "proof/$1" proof/paired.cob proof/diag-rank.cob "proof/$2" build/profile.o build/support.o 2>&1 | tee "proof/$1.compile"
}
compile_service baseline diag-bigint.cob
compile_service candidate free-forward-bigint.cob
run_one() {
    local key="$1-$2" rc=0
    test ! -e "proof/$key.exit"
    limit /usr/bin/time -v -o "proof/$key.time" "./proof/$2" "$1" > "proof/$key.log" 2> "proof/$key.err" || rc=$?
    echo "$rc" > "proof/$key.exit"
    test "$rc" = 0
    limit python3 "$q/compare.py" "$1" "$2" | tee "proof/$key.verify"
}
run_one FOUR baseline
run_one FOUR candidate
run_one SIX candidate
run_one SIX baseline
