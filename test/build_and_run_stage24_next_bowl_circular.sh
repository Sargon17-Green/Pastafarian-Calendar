#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage24/native evidence/stage24
ev=evidence/stage24
parent='63b84ef29d864cdd029e4ea7f70e2542c00f6ac3'
source_blob='8287cb532c8fb7ee675c67f2fde15465267ccd39'
normative_blob='cccddafdf05bc2eb409b060e6f873331b9e24d49'
stage23_oracle_blob='d8cf22bfee8b2ca9b4a6a426db4b95c2e805ae69'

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
expected_paths="$(printf '%s\n' '.github/workflows/stage24-native-object-pascal.yml' 'DEVELOPMENT_STAGE.md' 'docs/STAGE24_DISCOVERY12_NEXT_BOWL_CIRCULAR_20261205.md' 'docs/stage24_next_bowl_circular_oracle.py' 'test/build_and_run_stage24_next_bowl_circular.sh' 'test/stage24_next_bowl_circular_probe.pas' | LC_ALL=C sort)"
actual_paths="$(git diff --name-only "$parent" HEAD | LC_ALL=C sort)"
printf '%s\n' "$actual_paths" > "$ev/changed-paths.txt"
test "$actual_paths" = "$expected_paths"
test "$(git rev-parse "$parent:src/PastafariCalendar.pas")" = "$source_blob"
test "$(git rev-parse HEAD:src/PastafariCalendar.pas)" = "$source_blob"
test "$(git rev-parse "$parent:test/NormativeOracle.pas")" = "$normative_blob"
test "$(git rev-parse HEAD:test/NormativeOracle.pas)" = "$normative_blob"
test "$(git rev-parse "$parent:docs/stage23_order_at46_patch_oracle.py")" = "$stage23_oracle_blob"
git diff --quiet "$parent" HEAD -- src/PastafariCalendar.pas src/BigInt.pas test/NormativeOracle.pas docs/stage23_order_at46_patch_oracle.py test/stage23_order_at46_patch_probe.pas test/build_and_run_stage23_order_at46_patch.sh
printf '%s\n' 'PRODUCTION_AND_ACCEPTED_STAGE23_BASELINE_UNCHANGED=PASS' | tee "$ev/static-scope-guard.txt"

fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = '3.2.2'
python3 --version | tee "$ev/python-version.txt"
python3 -m py_compile docs/stage23_order_at46_patch_oracle.py docs/stage24_next_bowl_circular_oracle.py
ulimit -v 1048576
ulimit -t 300
mkdir -p "$ev/stage20-inputs"
timeout 90s python3 docs/stage20_bowl_simultaneous_commit_oracle.py generate "$ev/stage20-inputs" | tee "$ev/stage20-input-generation.txt"
timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage24/native" -FE"$PWD/build/stage24/native" test/stage24_next_bowl_circular_probe.pas 2>&1 | tee "$ev/compile.log"
set +e
timeout 180s build/stage24/native/stage24_next_bowl_circular_probe "$ev/stage20-inputs/oracle_inputs.tsv" "$ev/native.tsv" "$ev/invalid-checks.txt" > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/native.stderr"
grep -Fx 'scenarios=12 queries=72 production_next=72/72 legacy_next=72/72 ask_bowl=72/72 final_bowls=72/72 latch=12/12 invalid_production=2/2 invalid_legacy=2/2 unexpected=0' "$ev/native.stdout"
timeout 120s python3 docs/stage24_next_bowl_circular_oracle.py verify "$ev" | tee "$ev/summary.txt"
python3 - "$ev" <<'PYZIP'
from pathlib import Path
import sys
import zipfile
root=Path(sys.argv[1])
archive=root/"bundle.zip"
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
echo 'Stage24 DISCOVERY12 circular next-bowl live legacy path and independent expected-red PASS.'
