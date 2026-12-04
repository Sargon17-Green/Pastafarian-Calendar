#!/usr/bin/env bash
set -euo pipefail
source_dir=$(realpath "$1")
qa=$(realpath "$2")
evidence=$(realpath "$3")
cd "$source_dir"
source_sha=cc31044a71c63703af5e65dfeebcb8898e351f04
[[ $(git rev-parse HEAD) == "$source_sha" ]]
git diff --quiet HEAD --
for pair in 'src/post_stir_12.lua a2d6a01fa4cbec6763b0bdc69566e86da976fc83' 'src/spaghetti.lua bf83ab148cfb08adb4ce8f58a7ae0ef1519ddaef' 'src/bigint.lua fcff58bcaaf8bb3f205e7a9c624a51069c0e5a5d' 'test/normative_oracle.lua 8fab731dff7011b1a4c3a241c5d1cdefef1c2f1d' 'test/post_stir_12_tests.lua 1c6241b9145bd434556f705801466fe7d778f963' 'test/post_stir_12_independent.py cd9a1e918d1b5885b7fb494aedb8a75611bd8581'; do
  read -r path expected <<< "$pair"
  actual=$(git hash-object "$path")
  [[ $actual == "$expected" ]]
  printf '%s %s\n' "$actual" "$path" >> "$evidence/source-locks.txt"
done
(cd "$qa"; sha256sum -c <<'LOCKS'
de3eb7f3d29ce5dc7a2d184f42ac939cca7fb43bc3f7bb5279af4321e6b1d4f3  sauce_fixtures.json
7d565fe7bdcd22082824dd280d3a67b62e09fdf97bfe2b33808c4957a06f39f8  sauce_frozen_differential.lua
87edb20e7f249315bae1d3d3afa35fbff8d79764b7ae167918d1eff7e870f640  prepare_p01_overlay.py
LOCKS
) > "$evidence/fixture-locks.txt"
cp "$qa"/{sauce_fixtures.json,sauce_frozen_differential.lua,prepare_p01_overlay.py} "$evidence/"
cp test/post_stir_12_tests.lua "$evidence/original.lua"
python3 -I "$qa/prepare_p01_overlay.py" test/post_stir_12_tests.lua "$evidence/supplemental.lua" > "$evidence/generator.stdout" 2> "$evidence/generator.stderr"
[[ ! -s "$evidence/generator.stderr" ]]
printf '%s  %s\n' 536debbeb23d9c7a60d068b5a0b6f089929aff993ef849955b5a2d6bea60c446 "$evidence/supplemental.lua" | sha256sum -c >> "$evidence/fixture-locks.txt"
/usr/bin/lua5.3 -v > "$evidence/version.txt" 2>&1
grep -Eq '^Lua 5\.3\.6 ' "$evidence/version.txt"
dpkg-query -W lua5.3 > "$evidence/package.txt"
sha256sum /usr/bin/lua5.3 /usr/bin/luac5.3 > "$evidence/runtime-hashes.txt"
export LUA_PATH="$source_dir/src/?.lua;$source_dir/test/?.lua" LUA_PATH_5_3="$source_dir/src/?.lua;$source_dir/test/?.lua" LUA_CPATH='' LUA_CPATH_5_3=''
unset LUA_INIT LUA_INIT_5_3
set +e
{ /usr/bin/timeout -k 1s 4s /usr/bin/prlimit --cpu=1:1 --as=805306368:805306368 -- /bin/bash -c 'while :; do :; done' > "$evidence/cpu-probe.stdout" 2> "$evidence/cpu-probe.stderr"; probe_rc=$?; } 2>> "$evidence/cpu-probe.stderr"
set -e
printf '%s\n' "$probe_rc" > "$evidence/cpu-probe.exit"
[[ $probe_rc == 137 ]]
run_one() {
  local name=$1 cpu=$2 wall=$3
  shift 3
  set +e
  /usr/bin/time -o "$evidence/$name.resource" -f 'wall=%e\nuser=%U\nsys=%S\nrss=%M' /usr/bin/timeout -k 2s "${wall}s" /usr/bin/prlimit --cpu="$cpu:$cpu" --as=805306368:805306368 -- /bin/bash -c 'set -eu; receipt=$1; cpu=$2; shift 2; { printf "CPU_SOFT=%s\nCPU_HARD=%s\nAS_SOFT_KIB=%s\nAS_HARD_KIB=%s\n" "$(ulimit -St)" "$(ulimit -Ht)" "$(ulimit -Sv)" "$(ulimit -Hv)"; } > "$receipt"; [[ $(ulimit -St) == "$cpu" && $(ulimit -Ht) == "$cpu" && $(ulimit -Sv) == 786432 && $(ulimit -Hv) == 786432 ]]; exec "$@"' _ "$evidence/$name.limits" "$cpu" "$@" > "$evidence/$name.stdout" 2> "$evidence/$name.stderr"
  local rc=$?
  set -e
  printf '%s\n' "$rc" > "$evidence/$name.exit"
  [[ $rc == 0 && ! -s "$evidence/$name.stderr" ]]
}
run_one syntax 5 10 /usr/bin/luac5.3 -p src/post_stir_12.lua src/spaghetti.lua test/post_stir_12_tests.lua "$evidence/supplemental.lua" "$qa/sauce_frozen_differential.lua"
run_one original 180 185 /usr/bin/lua5.3 test/post_stir_12_tests.lua
run_one supplemental 180 185 /usr/bin/lua5.3 "$evidence/supplemental.lua"
run_one sauce 180 185 /usr/bin/lua5.3 "$qa/sauce_frozen_differential.lua"
for name in original supplemental; do
  for marker in 'POSTSTIR12_PRODUCTION_DIFFERENTIAL=PASS vectors=6/6' 'POSTSTIR12_INDEPENDENT_FIXTURES=PASS vectors=6/6' 'POSTSTIR12_STATE_ISOLATION=PASS ABA=1 input_immutable=6/6' 'SAUCE_POSTSTIR12_ORACLE_DIFFERENTIAL=PASS pairs=3/3'; do
    grep -Fx "$marker" "$evidence/$name.stdout" >/dev/null
  done
done
grep -Fx 'POSTSTIR12_INVALID_INPUTS=REJECTED 7/7' "$evidence/original.stdout" >/dev/null
grep -Fx 'POSTSTIR12_INVALID_INPUTS=REJECTED 11/11' "$evidence/supplemental.stdout" >/dev/null
grep -Fx 'P01_FROZEN_SAUCE_DIFFERENTIAL=PASS pairs=3/3 fields=54/54 each implementation' "$evidence/sauce.stdout" >/dev/null
python3 -I - "$evidence" <<'PY'
import math, pathlib, sys
p=pathlib.Path(sys.argv[1]); total_cpu=total_wall=0
for name,cpu,wall in [('syntax',5,10),('original',180,185),('supplemental',180,185),('sauce',180,185)]:
    lines=(p/(name+'.resource')).read_text().splitlines()
    pairs=[line.split('=') for line in lines]; assert len(pairs)==4
    d={k:float(v) for k,v in pairs}; assert set(d)=={'wall','user','sys','rss'}
    assert all(math.isfinite(v) and v>=0 for v in d.values())
    assert 0<=d['wall']<=wall and 0<=d['user']+d['sys']<=cpu and 0<d['rss']<=786432
    if name!='syntax': assert d['wall']>0 and d['user']+d['sys']>0
    total_cpu+=d['user']+d['sys'];total_wall+=d['wall']
assert total_cpu<=545 and total_wall<=565
print(f'RESOURCE_GATE=PASS test_cpu={total_cpu:.2f} test_wall={total_wall:.2f}')
PY
git diff --quiet HEAD --
printf 'P01_GATE_CANDIDATE_PASS=1\nSOURCE_SHA=%s\nFULLDATE_NOT_RUN=1\nSOAK_NOT_RUN=1\n' "$source_sha" > "$evidence/gate.txt"
