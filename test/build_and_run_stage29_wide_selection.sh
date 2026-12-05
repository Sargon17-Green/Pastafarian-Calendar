#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage29/native build/stage29/stage28-regression evidence/stage29/stage28-regression
ev=ev=evidence/stage29
actual_head="$(git rev-parse HEAD)"
actual_tree="$(git rev-parse HEAD^{tree})"
actual_parent="$(git rev-parse HEAD^)"
printf '%s\n' "$actual_head" | tee "$ev/source-sha.txt"
printf '%s\n' "$actual_tree" | tee "$ev/tree-sha.txt"
printf '%s\n' "$actual_parent" | tee "$ev/parent-sha.txt"
gh_sha="$(printenv GITHUB_SHA || true)"
gh_ref="$(printenv GITHUB_REF || true)"
if [[ -n "$gh_sha" ]]; then test "$actual_head" = "$gh_sha"; fi
if [[ -n "$gh_ref" ]]; then test "$gh_ref" = 'refs/heads/Object-Pascal+Português'; fi
git diff --check "$actual_parent" HEAD
test "$(git rev-parse HEAD:src/BigInt.pas)" = '6f7333e514a0dc2d6af0f0cbaaade230f372f189'
test "$(git rev-parse HEAD:test/NormativeOracle.pas)" = 'cccddafdf05bc2eb409b060e6f873331b9e24d49'
test "$(git rev-parse HEAD:docs/stage20_bowl_simultaneous_commit_oracle.py)" = '3d9149a0cc1af3cc0dcbaebcc63e7fa4866b9df9'
test "$(git rev-parse HEAD:docs/stage23_order_at46_patch_oracle.py)" = 'd8cf22bfee8b2ca9b4a6a426db4b95c2e805ae69'
test "$(git rev-parse HEAD:docs/stage25_ask_bowl_circular_oracle.py)" = 'd81d4051ec47a13b4948330852a7093e12bcd584'
test "$(git rev-parse HEAD:test/stage25_ask_bowl_circular_probe.pas)" = '7fe552d6f05f333f7f5817432c7d74a70f7d362a'
test "$(git rev-parse HEAD:test/stage26_short_rejection_probe.pas)" = '8e1c3fb94d6c3c2bf81ffae430d4f338182a27cf'
test "$(git rev-parse HEAD:test/stage27_short_rejection_probe.pas)" = 'd6e3b2428f1068dac48cdde978462fb3040ee4bf'
test "$(git rev-parse HEAD:test/stage28_wide_selection_probe.pas)" = '06fab656c23c1b876c0682095108a923c5e2221d'
git diff --quiet "$actual_parent" HEAD -- src/BigInt.pas test/NormativeOracle.pas docs/stage20_bowl_simultaneous_commit_oracle.py docs/stage23_order_at46_patch_oracle.py docs/stage25_ask_bowl_circular_oracle.py test/stage25_ask_bowl_circular_probe.pas test/stage26_short_rejection_probe.pas test/stage27_short_rejection_probe.pas test/stage28_wide_selection_probe.pas
grep -Fq 'function ChooseRankShort' src/PastafariCalendar.pas
grep -Fq 'function ChooseRankWide' src/PastafariCalendar.pas
test "$(grep -Fc 'if Stream.DirectionStep = 1 then' src/PastafariCalendar.pas)" -ge 2
if grep -Fq 'while BigCompare(Wide, Limit)' src/PastafariCalendar.pas; then exit 1; fi
printf '%s\n' 'DIRECTION_AWARE_SHORT_AND_WIDE_SOURCE_LOCKS=PASS' | tee "$ev/static-scope-guard.txt"
fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = '3.2.2'
python3 --version | tee "$ev/python-version.txt"
python3 -m py_compile docs/stage23_order_at46_patch_oracle.py docs/stage28_wide_selection_oracle.py docs/stage29_wide_selection_oracle.py
ulimit -v 1048576
ulimit -t 300
mkdir -p "$ev/stage20-inputs"
timeout 90s python3 docs/stage20_bowl_simultaneous_commit_oracle.py generate "$ev/stage20-inputs" | tee "$ev/stage20-input-generation.txt"

timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage29/native" -FE"$PWD/build/stage29/native" test/stage29_wide_selection_probe.pas 2>&1 | tee "$ev/compile.log"
set +e
timeout 180s build/stage29/native/stage29_wide_selection_probe normal "$ev/stage20-inputs/oracle_inputs.tsv" "$ev/native.tsv" "$ev/invalid.tsv" "$ev/invalid_stream.tsv" "$ev/edge.tsv" > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/native.stderr"
grep -Fx 'scenarios=12 streams=72/72 wide_queries=360/360 legacy_safe=288/288 high_oracle_only=72/72 invalid_n=216/216 invalid_stream=4/4 edge=4/4 unexpected=0' "$ev/native.stdout"

timeout 120s python3 docs/stage29_wide_selection_oracle.py verify "$ev" | tee "$ev/summary.txt"
grep -Fx 'streams=72 wide_queries=360 production=360/360 legacy_safe=288/288 high_oracle_only=72/72 invalid_n=216/216 invalid_stream=4/4 edge=4/4 safe_rejections=0 high_rejections=37/72 max_legacy_K=14466931696945930991609869266072424949561160579677309156139393381469893165058 max_case=scenario9_bowl3_direction_plus1 unexpected=0' "$ev/summary.txt"

# Stage28 discovery regression: accepted legacy path remains intact on the patched production source.
cp -a "$ev/stage20-inputs" "$ev/stage28-regression/"
timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage29/stage28-regression" -FE"$PWD/build/stage29/stage28-regression" test/stage28_wide_selection_probe.pas 2>&1 | tee "$ev/stage28-regression/compile.log"
set +e
timeout 180s build/stage29/stage28-regression/stage28_wide_selection_probe normal "$ev/stage20-inputs/oracle_inputs.tsv" "$ev/stage28-regression/native.tsv" "$ev/stage28-regression/invalid.tsv" > "$ev/stage28-regression/native.stdout" 2> "$ev/stage28-regression/native.stderr"
stage28_rc=$?
set -e
printf '%s\n' "$stage28_rc" | tee "$ev/stage28-regression/native-exit.txt"
test "$stage28_rc" -eq 0
test ! -s "$ev/stage28-regression/native.stderr"
grep -Fx 'scenarios=12 streams=72/72 safe_queries=144 safe_results=144/144 invalid_wide=216/216 unexpected=0' "$ev/stage28-regression/native.stdout"
timeout 120s python3 docs/stage28_wide_selection_oracle.py verify "$ev/stage28-regression" | tee "$ev/stage28-regression/summary.txt"
set +e
timeout --kill-after=1s 2s build/stage29/stage28-regression/stage28_wide_selection_probe stall "$ev/stage20-inputs/oracle_inputs.tsv" > "$ev/stage28-regression/timeout.stdout" 2> "$ev/stage28-regression/timeout.stderr"
stage28_timeout_rc=$?
set -e
printf '%s\n' "$stage28_timeout_rc" | tee "$ev/stage28-regression/timeout-exit.txt"
test "$stage28_timeout_rc" -eq 124
grep -Fx 'ENTER_LEGACY_CHOOSE_RANK_WIDE scenario=9 bowl=3 seal=1 N=14474011154664524427946373126085988481488606899744601273200510697273257099265 first=85112201043010074985872837957274869524 step=1' "$ev/stage28-regression/timeout.stdout"
if grep -Fq 'UNEXPECTED_LEGACY_WIDE_COMPLETION' "$ev/stage28-regression/timeout.stdout"; then exit 1; fi
test ! -s "$ev/stage28-regression/timeout.stderr"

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
echo 'Stage29 PATCH14 production wide selection and Stage28 regression PASS.'
