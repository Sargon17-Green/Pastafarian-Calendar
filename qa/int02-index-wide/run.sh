#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
export PYTHONDONTWRITEBYTECODE=1
q=qa/int02-index-wide
mkdir proof
cp "$q"/run.sh qa/int02-index-double/double.py qa/int02-index-step/step.py qa/int02-row-carry/{generate.py,probe.cob,oracle.py} qa/int02-free-semantics/check.py qa/int02-perf-diagnostic/profile.c qa/int02-cache-snapshot/allocation_probe_support.c proof/
printf '%s\n' "$GITHUB_SHA" "$GITHUB_RUN_ID" "$GITHUB_RUN_ATTEMPT" > proof/identity.txt
test "$GITHUB_RUN_ATTEMPT" = 1
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test "$(git rev-parse HEAD^)" = 83a34dbb5810993802e3d4041175716c0b94e8bc
git diff --name-only HEAD^ HEAD > proof/files.txt
printf '%s\n' .github/workflows/int02-index-wide-once.yml "$q"/{README.md,run.sh} | diff - proof/files.txt
limit() {
    /usr/bin/prlimit --cpu=55:60 --as=805306368:805306368 -- timeout --kill-after=5s 85s "$@"
}
limit bash -c 'ulimit -St; ulimit -Ht; ulimit -Sv; ulimit -Hv' > proof/limits.txt
printf '55\n60\n786432\n786432\n' | diff - proof/limits.txt
limit python3 qa/int02-perf-diagnostic/generate.py | tee proof/diag.txt
test "$(getconf LONG_BIT)" = 64
limit python3 qa/int02-free-pool/generate.py | tee proof/pool.txt
limit python3 proof/generate.py | tee proof/transform.txt
limit python3 proof/step.py | tee proof/index.txt
limit python3 proof/double.py | tee proof/double.txt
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
9bcdbff7eb0a3dcf9c15c50b388d657b88d85a202bbdf712f40b661db413ac11  proof/step.cob
8b56da3b2c18e7e6248994f3dee3f53f2a6c5eac72e891c5e96cd7c86fc058ea  proof/marked.cob
b9d32cc6e8484548a819847ce407f5325cf1f68e402418807d293119a5b0f1c6  proof/index.diff
de23787c49b690d904da4be49745baec0d6315d364ea11e7d804dc07c8c10b7f  proof/step.py
b16fcf344b44178626df2c98ddd6a0cc76c38d29d4e2e840dd1a2ea1d58fe18b  proof/double.py
0021827cd81d14c583f658dd4ffd4a25b6f768b238eaa207286555b3447cf9cf  proof/double.cob
5ec37962f155b325e965c1f9d6d3397efa63265700d8db533262958246f8904f  proof/double-trace.cob
d451081d7644752ac5fd5770f54be388fc30caac45477ca7db015c4a538da901  proof/double.diff
END
cobc --version | tee proof/compiler.log
grep -F 'cobc (GnuCOBOL) 3.1.2.0' proof/compiler.log
flags=(-std=default -free -Wall -Wextra -Wno-terminator -Wstrict-typing -Wcall-params -Wlinkage -Wtruncate -Werror)
cp proof/double.cob proof/pairwide.cob
cmp proof/double.cob proof/pairwide.cob
limit cobc -C "${flags[@]}" -o proof/pairwide.c proof/pairwide.cob > proof/translate.log 2>&1
test -s proof/pairwide.c
test -s proof/pairwide.c.h
test -s proof/pairwide.c.l.h
limit gcc -std=c11 -Wall -Wextra -Werror -O2 -c proof/profile.c -o build/profile.o
limit gcc -std=c11 -Wall -Wextra -Werror -O2 -c proof/allocation_probe_support.c -o build/support.o
compile_service() {
    limit cobc "${flags[@]}" -x -o "proof/$1" proof/probe.cob "proof/$2.cob" build/profile.o build/support.o 2>&1 | tee "proof/$1.compile"
}
compile_service pairwide pairwide
mv proof/trace.cob proof/row-trace.cob
mv proof/double-trace.cob proof/trace.cob
compile_service trace trace
sha256sum proof/{pairwide,trace} | tee proof/binaries.txt
run_one() {
    local key="$1" rc=0
    test ! -e "proof/$key.exit"
    limit /usr/bin/time -v -o "proof/$key.time" "./proof/$key" < "proof/$2.in" > "proof/$key.log" 2> "proof/$key.err" || rc=$?
    echo "$rc" > "proof/$key.exit"
    test "$rc" = 0
    limit python3 - "$key" "$3" <<'PY' | tee "proof/$key.verify"
import json, sys
from pathlib import Path
sys.path.insert(0, "proof")
import oracle
key = sys.argv[1]
oracle.verify(key)
assert json.loads(Path("proof",key+".json").read_text())["stable"] == sys.argv[2]
PY
}
run_one pairwide signed ca9ea2eb30c612ad02f3a7111bc657507f8ea700f8d885743b1c67916ad1dfba
run_one trace switch 23643c9253858bafe505083351b2d187273e46d70a6514cb7db62230dc20fffb
