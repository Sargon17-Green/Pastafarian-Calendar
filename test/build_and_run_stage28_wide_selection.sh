#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage28/native evidence/stage28
ev=evidence/stage28
parent='b4fbf66bca593d47d129e6392385396a968d99ab'
source_blob='6ebbd06839f4359b833575ad1b26ba53145b92ef'
bigint_blob='6f7333e514a0dc2d6af0f0cbaaade230f372f189'
normative_blob='cccddafdf05bc2eb409b060e6f873331b9e24d49'
stage20_oracle_blob='3d9149a0cc1af3cc0dcbaebcc63e7fa4866b9df9'
stage23_oracle_blob='d8cf22bfee8b2ca9b4a6a426db4b95c2e805ae69'
stage25_oracle_blob='d81d4051ec47a13b4948330852a7093e12bcd584'
stage27_oracle_blob='67a2bd8ffc507b40b7242b0c0f9bdf9ea2c14589'
stage27_probe_blob='d6e3b2428f1068dac48cdde978462fb3040ee4bf'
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
expected_paths="$(printf '%s\n' '.github/workflows/stage28-native-object-pascal.yml' 'docs/STAGE28_DISCOVERY14_WIDE_SELECTION_20261205.md' 'docs/stage28_wide_selection_oracle.py' 'test/build_and_run_stage28_wide_selection.sh' 'test/stage28_wide_selection_probe.pas' | LC_ALL=C sort)"
actual_paths="$(git diff --name-only "$parent" HEAD | LC_ALL=C sort)"
printf '%s\n' "$actual_paths" > "$ev/changed-paths.txt"
test "$actual_paths" = "$expected_paths"
test "$(git rev-parse "$parent:src/PastafariCalendar.pas")" = "$source_blob"
test "$(git rev-parse "$parent:src/BigInt.pas")" = "$bigint_blob"
test "$(git rev-parse "$parent:test/NormativeOracle.pas")" = "$normative_blob"
test "$(git rev-parse "$parent:docs/stage20_bowl_simultaneous_commit_oracle.py")" = "$stage20_oracle_blob"
test "$(git rev-parse "$parent:docs/stage23_order_at46_patch_oracle.py")" = "$stage23_oracle_blob"
test "$(git rev-parse "$parent:docs/stage25_ask_bowl_circular_oracle.py")" = "$stage25_oracle_blob"
test "$(git rev-parse "$parent:docs/stage27_short_rejection_oracle.py")" = "$stage27_oracle_blob"
test "$(git rev-parse "$parent:test/stage27_short_rejection_probe.pas")" = "$stage27_probe_blob"
git diff --quiet "$parent" HEAD -- src/PastafariCalendar.pas src/BigInt.pas test/NormativeOracle.pas docs/stage20_bowl_simultaneous_commit_oracle.py docs/stage23_order_at46_patch_oracle.py docs/stage25_ask_bowl_circular_oracle.py docs/stage27_short_rejection_oracle.py test/stage27_short_rejection_probe.pas
test -z "$(git diff --numstat "$parent" HEAD -- src/PastafariCalendar.pas)"
grep -Fq 'function ChooseRankWide' test/NormativeOracle.pas
grep -Fq 'while BigCompare(Wide, Limit) > 0 do' test/NormativeOracle.pas
printf '%s\n' 'SOURCE_SCOPE_AND_ACCEPTED_STAGE_LOCKS=PASS' | tee "$ev/static-scope-guard.txt"

fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = '3.2.2'
python3 --version | tee "$ev/python-version.txt"
python3 -m py_compile docs/stage23_order_at46_patch_oracle.py docs/stage28_wide_selection_oracle.py
ulimit -v 1048576
ulimit -t 300
mkdir -p "$ev/stage20-inputs"
timeout 90s python3 docs/stage20_bowl_simultaneous_commit_oracle.py generate "$ev/stage20-inputs" | tee "$ev/stage20-input-generation.txt"

timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage28/native" -FE"$PWD/build/stage28/native" test/stage28_wide_selection_probe.pas 2>&1 | tee "$ev/compile.log"
set +e
timeout 180s build/stage28/native/stage28_wide_selection_probe normal "$ev/stage20-inputs/oracle_inputs.tsv" "$ev/native.tsv" "$ev/invalid.tsv" > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/native.stderr"
grep -Fx 'scenarios=12 streams=72/72 safe_queries=144 safe_results=144/144 invalid_wide=216/216 unexpected=0' "$ev/native.stdout"

timeout 120s python3 docs/stage28_wide_selection_oracle.py verify "$ev" | tee "$ev/summary.txt"
grep -Fx 'streams=72 safe_queries=144 safe_results=144/144 invalid_wide=216/216 safe_rejections=0 high_n_rejections=37/72 max_legacy_K=28940942851610455419556242392158413431049767479421910429339904078743150264322 max_case=scenario9_bowl3_direction_plus1 unexpected=0' "$ev/summary.txt"

set +e
timeout --kill-after=1s 2s build/stage28/native/stage28_wide_selection_probe stall "$ev/stage20-inputs/oracle_inputs.tsv" > "$ev/timeout.stdout" 2> "$ev/timeout.stderr"
timeout_rc=$?
set -e
printf '%s\n' "$timeout_rc" | tee "$ev/timeout-exit.txt"
test "$timeout_rc" -eq 124
grep -Fx 'ENTER_LEGACY_CHOOSE_RANK_WIDE scenario=9 bowl=3 seal=1 N=14474011154664524427946373126085988481488606899744601273200510697273257099265 first=85112201043010074985872837957274869524 step=1' "$ev/timeout.stdout"
if grep -Fq 'UNEXPECTED_LEGACY_WIDE_COMPLETION' "$ev/timeout.stdout"; then exit 1; fi
test ! -s "$ev/timeout.stderr"

python3 - "$ev" <<'PYZIP'
from pathlib import Path
import sys, zipfile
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
echo 'Stage28 DISCOVERY14 live wide-selection path and bounded expected-red PASS.'
