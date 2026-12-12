#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
export PYTHONDONTWRITEBYTECODE=1
q=qa/int02-free-pool
mkdir -p proof
cp "$q"/{run.sh,generate.py,model.py,assess.py} qa/int02-free-semantics/{probe.cob,check.py} qa/int02-free-order/{order.cob,timer.c,verify_order.py} qa/int02-free-comparison/{prepare.py,cache.py,compare.py} qa/int02-perf-diagnostic/profile.c qa/int02-cache-snapshot/allocation_probe_support.c proof/
printf '%s\n' "$GITHUB_SHA" "$GITHUB_RUN_ID" "$GITHUB_RUN_ATTEMPT" > proof/identity.txt
test "$GITHUB_RUN_ATTEMPT" = 1
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test "$(git rev-parse HEAD^)" = cfd66bbdabc7470c094050062aee3fd7879a41d2
git diff --exit-code HEAD^ HEAD -- src qa/int02-cache-snapshot qa/int02-max-legal qa/int02-perf-diagnostic qa/int02-free-forward qa/int02-free-semantics qa/int02-free-comparison qa/int02-free-order .github/approvals
limit() {
    /usr/bin/prlimit --cpu=55:60 --as=805306368:805306368 -- timeout --kill-after=5s 85s "$@"
}
limit bash -c 'ulimit -St; ulimit -Ht; ulimit -Sv; ulimit -Hv' > proof/limits.txt
printf '55\n60\n786432\n786432\n' | diff - proof/limits.txt
test "$(getconf LONG_BIT)" = 64
limit python3 "$q/model.py" | tee proof/model.log
limit python3 qa/int02-perf-diagnostic/generate.py | tee proof/diag.txt
cp build/diag-bigint.cob build/diag-rank.cob proof/
limit python3 "$q/generate.py" | tee proof/pool.txt
limit python3 qa/int02-free-semantics/check.py prepare | tee proof/selftest.txt
mv proof/expected.json proof/sem-expected.json
limit python3 qa/int02-free-order/verify_order.py prepare
limit python3 qa/int02-free-comparison/prepare.py | tee proof/paired.txt
sha256sum --check <<'END'
206dc654e3376d6b53be0bb07237e343af87dd6bb3bf977ac18ed157451c11ee  proof/probe.cob
69f64e9d71fc74f13f9e305ba8185ab8ce120404e7daf59da665ad8552db5855  proof/check.py
19ae1b11397d444073e2ead28e14588f10b11218ec62cb6265e4402eed77d8b2  proof/order.cob
6272148e88801c33356dc84e78cf40297d1fbb4ced3ce32e30a7ca48f92256c8  proof/timer.c
518d173753f08ff7918be2cb8281c26eecfd57fe2a8164f802fd1db46510ece1  proof/verify_order.py
605b4b3186bd87a50e64fa92ce47167b22ab568ed04a20943c8e14810ae41238  proof/prepare.py
32fa0bc5acd8300889bfd07ec0ed14ac44e87e5a04a186cbb03fb54a3d332810  proof/cache.py
9933134e68dad7dd5af75067d75bb0ad7be09e84f9e07de2ddd4fd920428b344  proof/compare.py
741a6e9146ea1599775ad2eb8ad83b2f025f31a04199478470955d0383a67573  proof/pool.cob
6d57c88f135fc34025dedc8f4378e98d64701c399be22f4b966a32e3d366a4da  proof/diag-bigint.cob
aabaa5977f76f019defe1f36b15a0e5d784b67022c878e94fb661a0607999a59  proof/diag-rank.cob
06487a9d71007da3d26ddd5cce436e4721b522acfac78f625dd5267f4e5bbc5d  proof/paired.cob
dd2f15f460dd17b0c959cb21e3045274bcbc5effc50de6f1e2c05201bd49d613  proof/order-expected.json
ab67dd0d502464ef82273e51ce546bb2ae8911e34a7578c436823bf53a0b7709  proof/expected.json
4e8b6bb1e3741e482ca630151c04ee4ea332e1299a5eefa5a5a54c3347d9a929  proof/profile.c
899b294d51cc12fd11b67cfbc46590c33a35f9bd1f0bf5b4c7540997f8112688  proof/allocation_probe_support.c
4457407e7c48075e317a079bfbb42bbeafb41d9fda63354eb1c9ebe7106ed880  proof/sem-expected.json
END
cobc --version | tee proof/compiler.log
grep -F 'cobc (GnuCOBOL) 3.1.2.0' proof/compiler.log
limit gcc -std=c11 -Wall -Wextra -Werror -O2 -c proof/profile.c -o build/profile.o
limit gcc -std=c11 -Wall -Wextra -Werror -O2 -c proof/allocation_probe_support.c -o build/support.o
limit gcc -std=c11 -Wall -Wextra -Werror -O2 -c proof/timer.c -o build/timer.o
compile_probe() {
    local name="$1"
    shift
    limit cobc -std=default -free -Wall -Wextra -Wno-terminator -Wstrict-typing -Wcall-params -Wlinkage -Wtruncate -Werror -x -o "proof/$name" "$@" proof/pool.cob build/profile.o build/support.o build/timer.o 2>&1 | tee "proof/$name.compile"
}
compile_probe semantics proof/probe.cob
compile_probe order proof/order.cob
compile_probe paired proof/paired.cob proof/diag-rank.cob
run_probe() {
    local key="$1" label="$2" rc=0
    shift 2
    test ! -e "proof/$key.exit"
    limit /usr/bin/time -v -o "proof/$key.time" "$@" > "proof/$key.log" 2> "proof/$key.err" || rc=$?
    echo "$rc" > "proof/$key.exit"
    test "$rc" = 0
    limit python3 "$q/assess.py" "$label" | tee "proof/$key.verify"
}
run_probe semantics semantics ./proof/semantics
run_probe order order ./proof/order
run_probe FOUR-pool FOUR ./proof/paired FOUR
run_probe SIX-pool SIX ./proof/paired SIX
