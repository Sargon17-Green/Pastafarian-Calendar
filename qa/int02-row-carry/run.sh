#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
export PYTHONDONTWRITEBYTECODE=1
q=qa/int02-row-carry
mkdir -p proof
cp "$q"/{run.sh,generate.py,probe.cob,oracle.py} qa/int02-free-semantics/check.py qa/int02-perf-diagnostic/profile.c qa/int02-cache-snapshot/allocation_probe_support.c proof/
printf '%s\n' "$GITHUB_SHA" "$GITHUB_RUN_ID" "$GITHUB_RUN_ATTEMPT" > proof/identity.txt
test "$GITHUB_RUN_ATTEMPT" = 1
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test "$(git rev-parse HEAD^)" = 83fd578270aa3073140235cd61fefb94b758e873
git diff --name-only HEAD^ HEAD > proof/files.txt
if grep -Ev '^([.]github/workflows/int02-row-carry-once[.]yml|qa/int02-row-carry/(probe[.]cob|oracle[.]py|generate[.]py|run[.]sh|README[.]md))$' proof/files.txt; then exit 2; fi
limit() {
    /usr/bin/prlimit --cpu=55:60 --as=805306368:805306368 -- timeout --kill-after=5s 85s "$@"
}
limit bash -c 'ulimit -St; ulimit -Ht; ulimit -Sv; ulimit -Hv' > proof/limits.txt
printf '55\n60\n786432\n786432\n' | diff - proof/limits.txt
limit python3 qa/int02-perf-diagnostic/generate.py | tee proof/diag.txt
test "$(getconf LONG_BIT)" = 64
limit python3 qa/int02-free-pool/generate.py | tee proof/pool.txt
limit python3 proof/generate.py | tee proof/transform.txt
limit python3 proof/oracle.py | tee proof/fixtures.txt
sha256sum --check <<'END'
741a6e9146ea1599775ad2eb8ad83b2f025f31a04199478470955d0383a67573  proof/pool.cob
69bf3e1536c9f7ea0943503930c1533f89f19b32c439fe2635f38a4b937b57b4  proof/row.cob
7af468241df7cb79d439793f0938cf9dc918078aca5b7ceef2525f520cb1602b  proof/trace.cob
ca9268183f84990fef5427ae0c24bf6c8c701542738612b06571248442d17b55  proof/kernel.diff
05c6beec498a6eb622e6281d4659e1b46a2125467c78038fc1c521e1d34969dc  proof/signed.in
5b46d3d068d4151d47370c915d326c936cf4ee373a02566a0b385f051d9081fe  proof/signed.expected
e6477b1127f8160f0e6606ec3b65fd841a08b553876f5944178445a6890ddeb6  proof/switch.in
790602eac0bd67f47567640184f4b70f839571214d94f1e5ba0441514b3c97b2  proof/switch.expected
6b2e8d62ef78685fb80a61b8f435c01b2702930856d8a47e010ed5a673acafb5  proof/probe.cob
36ded88eaf9fa1f07e1b61e83ede0ef1eb1982b34f3365c0826d75b8c2e15a17  proof/oracle.py
f3f80a69d25a97cda53fa1b2a8ef60c4d943b0c8241b7957f8ec1cd956dc047d  proof/generate.py
69f64e9d71fc74f13f9e305ba8185ab8ce120404e7daf59da665ad8552db5855  proof/check.py
4e8b6bb1e3741e482ca630151c04ee4ea332e1299a5eefa5a5a54c3347d9a929  proof/profile.c
899b294d51cc12fd11b67cfbc46590c33a35f9bd1f0bf5b4c7540997f8112688  proof/allocation_probe_support.c
END
cobc --version | tee proof/compiler.log
grep -F 'cobc (GnuCOBOL) 3.1.2.0' proof/compiler.log
limit gcc -std=c11 -Wall -Wextra -Werror -O2 -c proof/profile.c -o build/profile.o
limit gcc -std=c11 -Wall -Wextra -Werror -O2 -c proof/allocation_probe_support.c -o build/support.o
compile_service() {
    limit cobc -std=default -free -Wall -Wextra -Wno-terminator -Wstrict-typing -Wcall-params -Wlinkage -Wtruncate -Werror -x -o "proof/$1" proof/probe.cob "proof/$1.cob" build/profile.o build/support.o 2>&1 | tee "proof/$1.compile"
}
for name in pool row trace; do compile_service "$name"; done
sha256sum proof/{pool,row,trace} | tee proof/binaries.txt
run_one() {
    local key="$1" rc=0
    test ! -e "proof/$key.exit"
    limit /usr/bin/time -v -o "proof/$key.time" "./proof/$key" < "proof/$2.in" > "proof/$key.log" 2> "proof/$key.err" || rc=$?
    echo "$rc" > "proof/$key.exit"
    test "$rc" = 0
    limit python3 proof/oracle.py "$key" | tee "proof/$key.verify"
}
run_one pool signed
run_one row signed
run_one trace switch
