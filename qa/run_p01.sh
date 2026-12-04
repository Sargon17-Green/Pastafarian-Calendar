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
b1d5e7883c2b3c3b0e924f75165cd03a97d0786ac2d908237c6ca4b2c9dc3cad  sauce_fixtures.json
8a4ede0b1db17138982a1d28784b12e5dc4bfdb9cb6153a2d63cc033cb9d8907  sauce_frozen_differential.lua
LOCKS
) > "$evidence/fixture-locks.txt"
cp "$qa"/{sauce_fixtures.json,sauce_frozen_differential.lua} "$evidence/"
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
run_one syntax 5 10 /usr/bin/luac5.3 -p src/post_stir_12.lua src/spaghetti.lua "$qa/sauce_frozen_differential.lua"
run_one sauce 180 185 /usr/bin/lua5.3 "$qa/sauce_frozen_differential.lua"
grep -Fx 'P01_FROZEN_SAUCE_DIFFERENTIAL=PASS pairs=3/3 fields=54/54 each implementation' "$evidence/sauce.stdout" >/dev/null
python3 -I - "$evidence" <<'PY'
import math, pathlib, sys
p=pathlib.Path(sys.argv[1]); total_cpu=total_wall=0
for name,cpu,wall in [('syntax',5,10),('sauce',180,185)]:
    lines=(p/(name+'.resource')).read_text().splitlines()
    pairs=[line.split('=') for line in lines]; assert len(pairs)==4
    d={k:float(v) for k,v in pairs}; assert set(d)=={'wall','user','sys','rss'}
    assert all(math.isfinite(v) and v>=0 for v in d.values())
    assert 0<=d['wall']<=wall and 0<=d['user']+d['sys']<=cpu and 0<d['rss']<=786432
    if name!='syntax': assert d['wall']>0 and d['user']+d['sys']>0
    total_cpu+=d['user']+d['sys'];total_wall+=d['wall']
assert total_cpu<=185 and total_wall<=195
print(f'RESOURCE_GATE=PASS test_cpu={total_cpu:.2f} test_wall={total_wall:.2f}')
PY
git diff --quiet HEAD --
printf 'P01_SAUCE_V2_GATE_CANDIDATE_PASS=1\nSOURCE_SHA=%s\nFULLDATE_NOT_RUN=1\nSOAK_NOT_RUN=1\n' "$source_sha" > "$evidence/gate.txt"
