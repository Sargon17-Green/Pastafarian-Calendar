#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
export PYTHONDONTWRITEBYTECODE=1
mkdir -p proof
printf '%s\n' "$GITHUB_SHA" "$GITHUB_RUN_ID" "$GITHUB_RUN_ATTEMPT" > proof/identity.txt
test "$GITHUB_RUN_ATTEMPT" = 1
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test "$(git rev-parse HEAD^)" = d66eb701321d7972192f3ce5454e0ee0b78f1018
git diff --name-only HEAD^ HEAD > proof/files.txt
if grep -Ev '^([.]github/workflows/int02-row-carry-codegen-once[.]yml|qa/int02-row-carry-codegen/(run[.]sh|README[.]md))$' proof/files.txt; then exit 2; fi
limit() {
    /usr/bin/prlimit --cpu=55:60 --as=805306368:805306368 -- timeout --kill-after=5s 85s "$@"
}
limit bash -c 'ulimit -St; ulimit -Ht; ulimit -Sv; ulimit -Hv' > proof/limits.txt
printf '55\n60\n786432\n786432\n' | diff - proof/limits.txt
limit python3 qa/int02-perf-diagnostic/generate.py | tee proof/diag.txt
test "$(getconf LONG_BIT)" = 64
limit python3 qa/int02-free-pool/generate.py | tee proof/pool.txt
cp qa/int02-row-carry/generate.py proof/row-generate.py
limit python3 proof/row-generate.py | tee proof/row-transform.txt
sha256sum --check <<'END'
741a6e9146ea1599775ad2eb8ad83b2f025f31a04199478470955d0383a67573  proof/pool.cob
69bf3e1536c9f7ea0943503930c1533f89f19b32c439fe2635f38a4b937b57b4  proof/row.cob
ca9268183f84990fef5427ae0c24bf6c8c701542738612b06571248442d17b55  proof/kernel.diff
f3f80a69d25a97cda53fa1b2a8ef60c4d943b0c8241b7957f8ec1cd956dc047d  proof/row-generate.py
END
cobc --version | tee proof/compiler.log
grep -F 'cobc (GnuCOBOL) 3.1.2.0' proof/compiler.log
for name in pool row; do
    limit cobc -C -std=default -free -Wall -Wextra -Wno-terminator -Wstrict-typing -Wcall-params -Wlinkage -Wtruncate -Werror -o "proof/$name.c" "proof/$name.cob" > "proof/$name.translate.log" 2>&1
    test -s "proof/$name.c"
done
printf '仅翻译成功；尚未完成生成代码审计；原生未执行。\n' > proof/state.txt
