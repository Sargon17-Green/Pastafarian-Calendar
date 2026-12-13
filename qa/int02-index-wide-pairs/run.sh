#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
export PYTHONDONTWRITEBYTECODE=1
q=qa/int02-index-wide-pairs
mkdir proof
cp "$q"/{run.sh,generate_pairs.py} qa/int02-index-step/step.py qa/int02-index-double/double.py qa/int02-free-pool/generate.py qa/int02-free-semantics/check.py qa/int02-perf-diagnostic/profile.c qa/int02-cache-snapshot/allocation_probe_support.c proof/
printf '%s\n' "$GITHUB_SHA" "$GITHUB_RUN_ID" "$GITHUB_RUN_ATTEMPT" > proof/identity.txt
test "$GITHUB_RUN_ATTEMPT" = 1
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test "$(git rev-parse HEAD^)" = c7e8e63aef21929ad2e663c263d36a0cb24c8a2e
git diff --name-only HEAD^ HEAD > proof/files.txt
printf '%s\n' .github/workflows/int02-index-wide-pairs-once.yml "$q"/{README.md,generate_pairs.py,run.sh} | diff - proof/files.txt
limit() {
    /usr/bin/prlimit --cpu=55:60 --as=805306368:805306368 -- timeout --kill-after=5s 85s "$@"
}
limit bash -c 'ulimit -St; ulimit -Ht; ulimit -Sv; ulimit -Hv' > proof/limits.txt
printf '55\n60\n786432\n786432\n' | diff - proof/limits.txt
limit python3 qa/int02-perf-diagnostic/generate.py | tee proof/diag.txt
test "$(getconf LONG_BIT)" = 64
limit python3 qa/int02-free-pool/generate.py | tee proof/pool.txt
cp build/diag-bigint.cob build/diag-rank.cob proof/
cp qa/int02-row-carry/generate.py proof/row-generate.py
limit python3 proof/row-generate.py | tee proof/row-transform.txt
limit python3 proof/step.py | tee proof/index.txt
limit python3 proof/double.py | tee proof/double.txt
cp proof/double.cob proof/pairwide.cob
cmp proof/double.cob proof/pairwide.cob
limit python3 "$q/generate_pairs.py" | tee proof/prepare.txt
sha256sum --check <<'END'
9bcdbff7eb0a3dcf9c15c50b388d657b88d85a202bbdf712f40b661db413ac11  proof/step.cob
b9d32cc6e8484548a819847ce407f5325cf1f68e402418807d293119a5b0f1c6  proof/index.diff
de23787c49b690d904da4be49745baec0d6315d364ea11e7d804dc07c8c10b7f  proof/step.py
b16fcf344b44178626df2c98ddd6a0cc76c38d29d4e2e840dd1a2ea1d58fe18b  proof/double.py
0021827cd81d14c583f658dd4ffd4a25b6f768b238eaa207286555b3447cf9cf  proof/pairwide.cob
d451081d7644752ac5fd5770f54be388fc30caac45477ca7db015c4a538da901  proof/double.diff
0f8f674df0e53a50eb57c5ec312fbb4c63f3ef26b5d7be93e158544ad65b6688  proof/expected.json
1e2a0a475ca2f0bdc1d1d39b3b83372b636f5bac055dbbb72f4be63b44daa9e5  proof/same-host.cob
aabaa5977f76f019defe1f36b15a0e5d784b67022c878e94fb661a0607999a59  proof/diag-rank.cob
69f64e9d71fc74f13f9e305ba8185ab8ce120404e7daf59da665ad8552db5855  proof/check.py
6d57c88f135fc34025dedc8f4378e98d64701c399be22f4b966a32e3d366a4da  proof/diag-bigint.cob
741a6e9146ea1599775ad2eb8ad83b2f025f31a04199478470955d0383a67573  proof/pool.cob
69bf3e1536c9f7ea0943503930c1533f89f19b32c439fe2635f38a4b937b57b4  proof/row.cob
ca9268183f84990fef5427ae0c24bf6c8c701542738612b06571248442d17b55  proof/kernel.diff
f3f80a69d25a97cda53fa1b2a8ef60c4d943b0c8241b7957f8ec1cd956dc047d  proof/row-generate.py
e312b96005971f7302ab38dccd95eca19dfbf9022eb8702ffa30126df6dec3c2  proof/cache.py
da1f1379091d7bffb1cc4b51b4562f55a671a49e2ed676af2c36b77f53b98187  proof/compare.py
4e8b6bb1e3741e482ca630151c04ee4ea332e1299a5eefa5a5a54c3347d9a929  proof/profile.c
899b294d51cc12fd11b67cfbc46590c33a35f9bd1f0bf5b4c7540997f8112688  proof/allocation_probe_support.c
END
cobc --version | tee proof/compiler.log
grep -F 'cobc (GnuCOBOL) 3.1.2.0' proof/compiler.log
limit gcc -std=c11 -Wall -Wextra -Werror -O2 -c proof/profile.c -o build/profile.o
limit gcc -std=c11 -Wall -Wextra -Werror -O2 -c proof/allocation_probe_support.c -o build/support.o
compile_service() {
    limit cobc -std=default -free -Wall -Wextra -Wno-terminator -Wstrict-typing -Wcall-params -Wlinkage -Wtruncate -Werror -x -o "proof/$1" proof/same-host.cob proof/diag-rank.cob "proof/$2" build/profile.o build/support.o 2>&1 | tee "proof/$1.compile"
}
compile_service step step.cob
compile_service pairwide pairwide.cob
sha256sum proof/{step,pairwide} | tee proof/binaries.txt
run_one() {
    local key="$1-$2" rc=0
    test ! -e "proof/$key.exit"
    limit /usr/bin/time -v -o "proof/$key.time" "./proof/$2" "$1" > "proof/$key.log" 2> "proof/$key.err" || rc=$?
    echo "$rc" > "proof/$key.exit"
    test "$rc" = 0
    limit python3 proof/compare.py "$1" "$2" | tee "proof/$key.verify"
}
run_one ELEVEN step
run_one ELEVEN pairwide
run_one FIFTEEN pairwide
run_one FIFTEEN step
