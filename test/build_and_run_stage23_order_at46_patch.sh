#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage23/native build/stage23/stage22/native evidence/stage23
ev=evidence/stage23
parent='5669c04c6463e31ae36134ecb24f7b856c65b581'
source_blob='62305265733ba23640a7f47084a23c1ddfad26d9'
normative_blob='cccddafdf05bc2eb409b060e6f873331b9e24d49'
stage22_oracle_blob='9d94724fcbb521b7fde699ea6993c134b7ecc77f'
stage22_probe_blob='8e9d2eedd7748c5e5b1e3df70511f55e34e8f2b2'
stage20_adapter_blob='ab4b5eb9883100ac4f491c72b7f845cfffc758fc'
stage21_probe_blob='99fa556e46bbb1d0cdfe565d50b12aa8b6dde659'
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
expected_paths="$(printf '%s\n' '.github/workflows/stage19-native-object-pascal.yml' '.github/workflows/stage20-native-object-pascal.yml' '.github/workflows/stage21-native-object-pascal.yml' '.github/workflows/stage23-native-object-pascal.yml' 'DEVELOPMENT_STAGE.md' 'docs/STAGE23_PATCH11_ORDER_AT46_LATCH_20261205.md' 'docs/stage23_order_at46_patch_oracle.py' 'src/PastafariCalendar.pas' 'test/build_and_run_stage20_bowl_simultaneous_commit.sh' 'test/build_and_run_stage21_bowl_simultaneous_commit.sh' 'test/build_and_run_stage23_order_at46_patch.sh' 'test/stage23_order_at46_patch_probe.pas' | LC_ALL=C sort)"
actual_paths="$(git diff --name-only "$parent" HEAD | LC_ALL=C sort)"
printf '%s\n' "$actual_paths" > "$ev/changed-paths.txt"
test "$actual_paths" = "$expected_paths"
test "$(git rev-parse "$parent:src/PastafariCalendar.pas")" = "$source_blob"
test "$(git rev-parse "$parent:test/NormativeOracle.pas")" = "$normative_blob"
test "$(git rev-parse HEAD:test/NormativeOracle.pas)" = "$normative_blob"
test "$(git rev-parse "$parent:docs/stage22_order_at46_latch_oracle.py")" = "$stage22_oracle_blob"
test "$(git rev-parse "$parent:test/stage22_order_at46_latch_probe.pas")" = "$stage22_probe_blob"
test "$(git rev-parse "$parent:test/Stage20BowlCommitAdapters.pas")" = "$stage20_adapter_blob"
test "$(git rev-parse "$parent:test/stage21_bowl_simultaneous_commit_probe.pas")" = "$stage21_probe_blob"
git diff --quiet "$parent" HEAD -- src/BigInt.pas test/NormativeOracle.pas test/Stage20BowlCommitAdapters.pas test/stage20_bowl_simultaneous_commit_probe.pas test/stage21_bowl_simultaneous_commit_probe.pas test/stage22_order_at46_latch_probe.pas docs/stage20_bowl_simultaneous_commit_oracle.py docs/stage22_order_at46_latch_oracle.py .github/workflows/stage22-native-object-pascal.yml
printf '%s\n' 'TEST_ONLY_NORMATIVE_ORACLE_AND_ACCEPTED_DISCOVERY_FILES_UNCHANGED=PASS' | tee "$ev/static-scope-guard.txt"
numstat="$(git diff --numstat "$parent" HEAD -- src/PastafariCalendar.pas)"
printf '%s\n' "$numstat" | tee "$ev/production-source-numstat.txt"
printf '%s\n' "$numstat" | awk -F '\t' 'NF==3 && $2==0 && $3=="src/PastafariCalendar.pas" {ok=1} END {exit !ok}'
fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = '3.2.2'
python3 --version | tee "$ev/python-version.txt"
python3 -m py_compile docs/stage20_bowl_simultaneous_commit_oracle.py docs/stage22_order_at46_latch_oracle.py docs/stage23_order_at46_patch_oracle.py
ulimit -v 1048576
ulimit -t 300
mkdir -p "$ev/stage20-inputs"
timeout 90s python3 docs/stage20_bowl_simultaneous_commit_oracle.py generate "$ev/stage20-inputs" | tee "$ev/stage20-input-generation.txt"
timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage23/native" -FE"$PWD/build/stage23/native" test/stage23_order_at46_patch_probe.pas 2>&1 | tee "$ev/compile.log"
set +e
timeout 180s build/stage23/native/stage23_order_at46_patch_probe "$ev/stage20-inputs/oracle_inputs.tsv" "$ev/native_stirs.tsv" "$ev/native_queries.tsv" "$ev/invalid-checks.txt" > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/native.stderr"
grep -Fx 'scenarios=12 stirs=144 stir_cells=864/864 pre_stir_bowls=72/72 final_bowls=72/72 latch_retained=12/12 next_queries=72/72 invalid_queries=2/2 unexpected=0' "$ev/native.stdout"
timeout 120s python3 docs/stage23_order_at46_patch_oracle.py verify "$ev" | tee "$ev/summary.txt"
mkdir -p "$ev/stage22/stage20-inputs"
cp -a "$ev/stage20-inputs/." "$ev/stage22/stage20-inputs/"
timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage23/stage22/native" -FE"$PWD/build/stage23/stage22/native" test/stage22_order_at46_latch_probe.pas 2>&1 | tee "$ev/stage22/compile.log"
set +e
timeout 180s build/stage23/stage22/native/stage22_order_at46_latch_probe "$ev/stage20-inputs/oracle_inputs.tsv" "$ev/stage22/native.tsv" > "$ev/stage22/native.stdout" 2> "$ev/stage22/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/stage22/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/stage22/native.stderr"
grep -Fx 'scenarios=12 bowls=72 production_latch=12/12 live_legacy_latch=12/12 production_next=72/72 legacy_next=72/72 poststir_final=72/72 unexpected=0' "$ev/stage22/native.stdout"
timeout 120s python3 docs/stage22_order_at46_latch_oracle.py verify "$ev/stage22" | tee "$ev/stage22/summary.txt"
python3 - "$ev" <<'PYZIP'
from pathlib import Path
import sys
import zipfile
root = Path(sys.argv[1])
archive = root / "bundle.zip"
with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.name not in {"bundle.zip", "manifest.sha256", "sha256.txt", "zip-crc.txt"}:
            zf.write(path, path.relative_to(root).as_posix())
with zipfile.ZipFile(archive, "r") as zf:
    bad = zf.testzip()
    if bad is not None:
        raise SystemExit(f"ZIP_CRC_FAIL={bad}")
    members = zf.namelist()
    for name in members:
        if name.lower().endswith((".txt", ".tsv", ".json", ".log", ".sha256")):
            zf.read(name).decode("utf-8", errors="strict")
(root / "zip-crc.txt").write_text(f"ZIP_TESTZIP=PASS\nZIP_MEMBERS={len(members)}\nSTRICT_UTF8=PASS\n", encoding="utf-8")
PYZIP
(
  cd "$ev"
  find . -type f ! -name 'manifest.sha256' ! -name 'sha256.txt' -printf '%P\0' | sort -z | xargs -0 sha256sum > manifest.sha256
  sha256sum -c manifest.sha256
  sha256sum manifest.sha256 > sha256.txt
)
cat "$ev/zip-crc.txt"
cat "$ev/sha256.txt"
echo 'Stage23 PATCH11 PostStir12 integration, latched order, and Stage22 regression PASS.'
