#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
export PYTHONDONTWRITEBYTECODE=1
q=qa/int02-free-order
mkdir -p proof
cp "$q"/{run.sh,order.cob,timer.c,verify_order.py} qa/int02-free-semantics/check.py qa/int02-perf-diagnostic/profile.c qa/int02-cache-snapshot/allocation_probe_support.c proof/
printf '%s\n' "$GITHUB_SHA" "$GITHUB_RUN_ID" "$GITHUB_RUN_ATTEMPT" > proof/identity.txt
test "$GITHUB_RUN_ATTEMPT" = 1
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test "$(git rev-parse HEAD^)" = 1d0cd5776a98e8080513971993ddc76fc5a317fd
git diff --exit-code HEAD^ HEAD -- src qa/int02-cache-snapshot qa/int02-max-legal qa/int02-perf-diagnostic qa/int02-free-forward qa/int02-free-semantics qa/int02-free-comparison .github/approvals
limit() {
    /usr/bin/prlimit --cpu=55:60 --as=805306368:805306368 -- timeout --kill-after=5s 85s "$@"
}
limit bash -c 'ulimit -St; ulimit -Ht; ulimit -Sv; ulimit -Hv' > proof/limits.txt
printf '55\n60\n786432\n786432\n' | diff - proof/limits.txt
limit python3 qa/int02-perf-diagnostic/generate.py | tee proof/diag.txt
cp build/diag-bigint.cob proof/
limit python3 "$q/verify_order.py" prepare
sha256sum --check <<'END'
dd2f15f460dd17b0c959cb21e3045274bcbc5effc50de6f1e2c05201bd49d613  proof/order-expected.json
69f64e9d71fc74f13f9e305ba8185ab8ce120404e7daf59da665ad8552db5855  proof/check.py
6d57c88f135fc34025dedc8f4378e98d64701c399be22f4b966a32e3d366a4da  proof/diag-bigint.cob
4e8b6bb1e3741e482ca630151c04ee4ea332e1299a5eefa5a5a54c3347d9a929  proof/profile.c
899b294d51cc12fd11b67cfbc46590c33a35f9bd1f0bf5b4c7540997f8112688  proof/allocation_probe_support.c
END
cobc --version | tee proof/compiler.log
grep -F 'cobc (GnuCOBOL) 3.1.2.0' proof/compiler.log
limit gcc -std=c11 -Wall -Wextra -Werror -O2 -c proof/profile.c -o build/profile.o
limit gcc -std=c11 -Wall -Wextra -Werror -O2 -c proof/allocation_probe_support.c -o build/support.o
limit gcc -std=c11 -Wall -Wextra -Werror -O2 -c proof/timer.c -o build/timer.o
limit cobc -std=default -free -Wall -Wextra -Wno-terminator -Wstrict-typing -Wcall-params -Wlinkage -Wtruncate -Werror -x -o proof/order proof/order.cob proof/diag-bigint.cob build/profile.o build/support.o build/timer.o 2>&1 | tee proof/order.compile
rc=0
limit /usr/bin/time -v -o proof/order.time ./proof/order > proof/order.log 2> proof/order.err || rc=$?
echo "$rc" > proof/order.exit
test "$rc" = 0
limit python3 "$q/verify_order.py" verify | tee proof/order.json
