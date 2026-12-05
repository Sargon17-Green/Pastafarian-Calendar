#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage25/native build/stage25/stage23 build/stage25/stage24 evidence/stage25
ev=evidence/stage25
parent='9adc99edd82cbbfff338e7179b7f73979ad0f65f'
source_blob='8287cb532c8fb7ee675c67f2fde15465267ccd39'
normative_blob='cccddafdf05bc2eb409b060e6f873331b9e24d49'
stage23_oracle_blob='d8cf22bfee8b2ca9b4a6a426db4b95c2e805ae69'
stage24_oracle_blob='d48da16ab96631efeb76cd9fbd1b775d2a400767'
actual_head="$(git rev-parse HEAD)"
actual_tree="$(git rev-parse HEAD^{tree})"
printf '%s\n' "$actual_head" | tee "$ev/source-sha.txt"
printf '%s\n' "$actual_tree" | tee "$ev/tree-sha.txt"
printf '%s\n' "$parent" | tee "$ev/parent-sha.txt"
gh_sha="$(printenv GITHUB_SHA || true)"
gh_ref="$(printenv GITHUB_REF || true)"
if [[ -n "$gh_sha" ]]; then test "$actual_head" = "$gh_sha"; fi
if [[ -n "$gh_ref" ]]; then test "$gh_ref" = 'refs/heads/Object-Pascal+Português'; fi
git merge-base --is-ancestor "$parent" HEAD
git diff --check "$parent" HEAD
expected_paths="$(printf '%s\n' '.github/workflows/stage20-native-object-pascal.yml' '.github/workflows/stage23-native-object-pascal.yml' '.github/workflows/stage24-native-object-pascal.yml' '.github/workflows/stage25-native-object-pascal.yml' 'DEVELOPMENT_STAGE.md' 'docs/STAGE25_PATCH12_ASK_BOWL_CIRCULAR_20261205.md' 'docs/stage25_ask_bowl_circular_oracle.py' 'src/PastafariCalendar.pas' 'test/build_and_run_stage25_ask_bowl_circular.sh' 'test/stage25_ask_bowl_circular_probe.pas' | LC_ALL=C sort)"
actual_paths="$(git diff --name-only "$parent" HEAD | LC_ALL=C sort)"
printf '%s\n' "$actual_paths" > "$ev/changed-paths.txt"
test "$actual_paths" = "$expected_paths"
test "$(git rev-parse "$parent:src/PastafariCalendar.pas")" = "$source_blob"
test "$(git rev-parse "$parent:test/NormativeOracle.pas")" = "$normative_blob"
test "$(git rev-parse HEAD:test/NormativeOracle.pas)" = "$normative_blob"
test "$(git rev-parse "$parent:docs/stage23_order_at46_patch_oracle.py")" = "$stage23_oracle_blob"
test "$(git rev-parse "$parent:docs/stage24_next_bowl_circular_oracle.py")" = "$stage24_oracle_blob"
git diff --quiet "$parent" HEAD -- src/BigInt.pas test/NormativeOracle.pas docs/stage23_order_at46_patch_oracle.py docs/stage24_next_bowl_circular_oracle.py test/stage23_order_at46_patch_probe.pas test/stage24_next_bowl_circular_probe.pas
numstat="$(git diff --numstat "$parent" HEAD -- src/PastafariCalendar.pas)"
printf '%s\n' "$numstat" | tee "$ev/production-source-numstat.txt"
printf '%s\n' "$numstat" | awk -F '\t' 'NF==3 && $2==0 && $3=="src/PastafariCalendar.pas" {ok=1} END {exit !ok}'
grep -Fq 'function AskBowlInSauceState' src/PastafariCalendar.pas
printf '%s\n' 'SOURCE_SCOPE_AND_NORMATIVE_LOCKS=PASS' | tee "$ev/static-scope-guard.txt"
fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = '3.2.2'
python3 --version | tee "$ev/python-version.txt"
python3 -m py_compile docs/stage23_order_at46_patch_oracle.py docs/stage24_next_bowl_circular_oracle.py docs/stage25_ask_bowl_circular_oracle.py
ulimit -v 1048576
ulimit -t 300
mkdir -p "$ev/stage20-inputs" "$ev/stage23/stage20-inputs" "$ev/stage24/stage20-inputs"
timeout 90s python3 docs/stage20_bowl_simultaneous_commit_oracle.py generate "$ev/stage20-inputs" | tee "$ev/stage20-input-generation.txt"
cp -a "$ev/stage20-inputs/." "$ev/stage23/stage20-inputs/"
cp -a "$ev/stage20-inputs/." "$ev/stage24/stage20-inputs/"

timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage25/stage23" -FE"$PWD/build/stage25/stage23" test/stage23_order_at46_patch_probe.pas 2>&1 | tee "$ev/stage23/compile.log"
set +e
timeout 180s build/stage25/stage23/stage23_order_at46_patch_probe "$ev/stage23/stage20-inputs/oracle_inputs.tsv" "$ev/stage23/native_stirs.tsv" "$ev/stage23/native_queries.tsv" "$ev/stage23/invalid-checks.txt" > "$ev/stage23/native.stdout" 2> "$ev/stage23/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/stage23/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/stage23/native.stderr"
grep -Fx 'scenarios=12 stirs=144 stir_cells=864/864 pre_stir_bowls=72/72 final_bowls=72/72 latch_retained=12/12 next_queries=72/72 invalid_queries=2/2 unexpected=0' "$ev/stage23/native.stdout"
timeout 120s python3 docs/stage23_order_at46_patch_oracle.py verify "$ev/stage23" | tee "$ev/stage23/summary.txt"

timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage25/stage24" -FE"$PWD/build/stage25/stage24" test/stage24_next_bowl_circular_probe.pas 2>&1 | tee "$ev/stage24/compile.log"
set +e
timeout 180s build/stage25/stage24/stage24_next_bowl_circular_probe "$ev/stage24/stage20-inputs/oracle_inputs.tsv" "$ev/stage24/native.tsv" "$ev/stage24/invalid-checks.txt" > "$ev/stage24/native.stdout" 2> "$ev/stage24/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/stage24/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/stage24/native.stderr"
grep -Fx 'scenarios=12 queries=72 production_next=72/72 legacy_next=72/72 ask_bowl=72/72 final_bowls=72/72 latch=12/12 invalid_production=2/2 invalid_legacy=2/2 unexpected=0' "$ev/stage24/native.stdout"
timeout 120s python3 docs/stage24_next_bowl_circular_oracle.py verify "$ev/stage24" | tee "$ev/stage24/summary.txt"

timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage25/native" -FE"$PWD/build/stage25/native" test/stage25_ask_bowl_circular_probe.pas 2>&1 | tee "$ev/compile.log"
set +e
timeout 180s build/stage25/native/stage25_ask_bowl_circular_probe "$ev/stage20-inputs/oracle_inputs.tsv" "$ev/native.tsv" "$ev/invalid-checks.txt" > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/native.stderr"
grep -Fx 'scenarios=12 queries=72 production_next=72/72 production_first=72/72 production_step=72/72 final_bowls=72/72 latch=12/12 invalid_production=2/2 invalid_legacy=2/2 unexpected=0' "$ev/native.stdout"
timeout 120s python3 docs/stage25_ask_bowl_circular_oracle.py verify "$ev" | tee "$ev/summary.txt"
grep -Fx 'scenarios=12 queries=72 production_ask_bowl=72/72 production_next=72/72 legacy_ask_bowl=72/72 final_bowls=72/72 latch=12/12 linear_clamp_red=12 match=60 direction_red=9 unexpected=0' "$ev/summary.txt"

python3 - "$ev" <<'PYZIP'
from pathlib import Path
import sys,zipfile
root=Path(sys.argv[1]); archive=root/"bundle.zip"
with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED) as zf:
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.name not in {"bundle.zip","manifest.sha256","sha256.txt","zip-crc.txt"}:
            zf.write(path,path.relative_to(root).as_posix())
with zipfile.ZipFile(archive,"r") as zf:
    bad=zf.testzip()
    if bad is not None: raise SystemExit(f"ZIP_CRC_FAIL={bad}")
    members=zf.namelist()
    for name in members:
        if name.lower().endswith((".txt",".tsv",".json",".log",".sha256")):
            zf.read(name).decode("utf-8",errors="strict")
(root/"zip-crc.txt").write_text(f"ZIP_TESTZIP=PASS\nZIP_MEMBERS={len(members)}\nSTRICT_UTF8=PASS\n",encoding="utf-8")
PYZIP
(
 cd "$ev"
 find . -type f ! -name 'manifest.sha256' ! -name 'sha256.txt' -printf '%P\0' | sort -z | xargs -0 sha256sum > manifest.sha256
 sha256sum -c manifest.sha256
 sha256sum manifest.sha256 > sha256.txt
)
cat "$ev/zip-crc.txt"
cat "$ev/sha256.txt"
echo 'Stage25 PATCH12 AskBowl circular production implementation and Stage23/24 regression PASS.'
