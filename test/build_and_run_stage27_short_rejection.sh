#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage27/native build/stage27/stage25 build/stage27/stage26 evidence/stage27
ev=evidence/stage27
parent='2700011accbbdbd40b20f756944a2665464a33a2'
source_blob='93b49e490ff3ba24dbd240ed16d980d3f51b5959'
normative_blob='cccddafdf05bc2eb409b060e6f873331b9e24d49'
stage25_oracle_blob='d81d4051ec47a13b4948330852a7093e12bcd584'
stage25_probe_blob='7fe552d6f05f333f7f5817432c7d74a70f7d362a'
stage26_oracle_blob='7b0ea735f6b304019409a2de4d7e2ac461a8ede3'
stage26_probe_blob='8e1c3fb94d6c3c2bf81ffae430d4f338182a27cf'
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
expected_paths="$(printf '%s\n' '.github/workflows/stage25-native-object-pascal.yml' '.github/workflows/stage26-native-object-pascal.yml' '.github/workflows/stage27-native-object-pascal.yml' 'DEVELOPMENT_STAGE.md' 'docs/STAGE27_PATCH13_SHORT_REJECTION_20261205.md' 'docs/stage27_short_rejection_oracle.py' 'src/PastafariCalendar.pas' 'test/build_and_run_stage27_short_rejection.sh' 'test/stage27_short_rejection_probe.pas' | LC_ALL=C sort)"
actual_paths="$(git diff --name-only "$parent" HEAD | LC_ALL=C sort)"
printf '%s\n' "$actual_paths" > "$ev/changed-paths.txt"
test "$actual_paths" = "$expected_paths"
test "$(git rev-parse "$parent:src/PastafariCalendar.pas")" = "$source_blob"
test "$(git rev-parse "$parent:test/NormativeOracle.pas")" = "$normative_blob"
test "$(git rev-parse HEAD:test/NormativeOracle.pas)" = "$normative_blob"
test "$(git rev-parse "$parent:docs/stage25_ask_bowl_circular_oracle.py")" = "$stage25_oracle_blob"
test "$(git rev-parse "$parent:test/stage25_ask_bowl_circular_probe.pas")" = "$stage25_probe_blob"
test "$(git rev-parse "$parent:docs/stage26_short_rejection_oracle.py")" = "$stage26_oracle_blob"
test "$(git rev-parse "$parent:test/stage26_short_rejection_probe.pas")" = "$stage26_probe_blob"
git diff --quiet "$parent" HEAD -- src/BigInt.pas test/NormativeOracle.pas docs/stage25_ask_bowl_circular_oracle.py test/stage25_ask_bowl_circular_probe.pas docs/stage26_short_rejection_oracle.py test/stage26_short_rejection_probe.pas
numstat="$(git diff --numstat "$parent" HEAD -- src/PastafariCalendar.pas)"
printf '%s\n' "$numstat" | tee "$ev/production-source-numstat.txt"
printf '%s\n' "$numstat" | awk -F '\t' 'NF==3 && $2==0 && $3=="src/PastafariCalendar.pas" {ok=1} END {exit !ok}'
grep -Fq 'function ChooseRankShort' src/PastafariCalendar.pas
printf '%s\n' 'SOURCE_SCOPE_AND_ACCEPTED_STAGE_LOCKS=PASS' | tee "$ev/static-scope-guard.txt"

fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = '3.2.2'
python3 --version | tee "$ev/python-version.txt"
python3 -m py_compile docs/stage23_order_at46_patch_oracle.py docs/stage25_ask_bowl_circular_oracle.py docs/stage26_short_rejection_oracle.py docs/stage27_short_rejection_oracle.py
ulimit -v 1048576
ulimit -t 300
mkdir -p "$ev/stage20-inputs" "$ev/stage25/stage20-inputs" "$ev/stage26/stage20-inputs"
timeout 90s python3 docs/stage20_bowl_simultaneous_commit_oracle.py generate "$ev/stage20-inputs" | tee "$ev/stage20-input-generation.txt"
cp -a "$ev/stage20-inputs/." "$ev/stage25/stage20-inputs/"
cp -a "$ev/stage20-inputs/." "$ev/stage26/stage20-inputs/"

timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage27/stage25" -FE"$PWD/build/stage27/stage25" test/stage25_ask_bowl_circular_probe.pas 2>&1 | tee "$ev/stage25/compile.log"
set +e
timeout 180s build/stage27/stage25/stage25_ask_bowl_circular_probe "$ev/stage25/stage20-inputs/oracle_inputs.tsv" "$ev/stage25/native.tsv" "$ev/stage25/invalid-checks.txt" > "$ev/stage25/native.stdout" 2> "$ev/stage25/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/stage25/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/stage25/native.stderr"
grep -Fx 'scenarios=12 queries=72 production_next=72/72 production_first=72/72 production_step=72/72 final_bowls=72/72 latch=12/12 invalid_production=2/2 invalid_legacy=2/2 unexpected=0' "$ev/stage25/native.stdout"
timeout 120s python3 docs/stage25_ask_bowl_circular_oracle.py verify "$ev/stage25" | tee "$ev/stage25/summary.txt"
grep -Fx 'scenarios=12 queries=72 production_ask_bowl=72/72 production_next=72/72 legacy_ask_bowl=72/72 final_bowls=72/72 latch=12/12 linear_clamp_red=12 match=60 direction_red=9 unexpected=0' "$ev/stage25/summary.txt"

timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage27/stage26" -FE"$PWD/build/stage27/stage26" test/stage26_short_rejection_probe.pas 2>&1 | tee "$ev/stage26/compile.log"
set +e
timeout 180s build/stage27/stage26/stage26_short_rejection_probe normal "$ev/stage26/stage20-inputs/oracle_inputs.tsv" "$ev/stage26/native.tsv" "$ev/stage26/invalid.tsv" > "$ev/stage26/native.stdout" 2> "$ev/stage26/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/stage26/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/stage26/native.stderr"
grep -Fx 'scenarios=12 streams=72 production_stream=72/72 safe_queries=216 safe_rank=216/216 invalid_short=216/216 unexpected=0' "$ev/stage26/native.stdout"
set +e
timeout --kill-after=1s 2s build/stage27/stage26/stage26_short_rejection_probe stall "$ev/stage26/stage20-inputs/oracle_inputs.tsv" > "$ev/stage26/timeout.stdout" 2> "$ev/stage26/timeout.stderr"
timeout_rc=$?
set -e
printf '%s\n' "$timeout_rc" | tee "$ev/stage26/timeout-exit.txt"
test "$timeout_rc" -eq 124
grep -F 'ENTER_LEGACY_CHOOSE_RANK_SHORT scenario=9 bowl=3 seal=1' "$ev/stage26/timeout.stdout"
test ! -s "$ev/stage26/timeout.stderr"
timeout 120s python3 docs/stage26_short_rejection_oracle.py verify "$ev/stage26" | tee "$ev/stage26/summary.txt"
grep -Fx 'scenarios=12 streams=72 safe_queries=216 safe_rank=216/216 invalid_short=216/216 high_n_rejections=37/72 max_K=170099574147693772611658117616551289067 modulo_only_red=37 legacy_timeout=EXPECTED_124 unexpected=0' "$ev/stage26/summary.txt"

timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage27/native" -FE"$PWD/build/stage27/native" test/stage27_short_rejection_probe.pas 2>&1 | tee "$ev/compile.log"
set +e
timeout 180s build/stage27/native/stage27_short_rejection_probe normal "$ev/stage20-inputs/oracle_inputs.tsv" "$ev/native.tsv" "$ev/invalid.tsv" "$ev/invalid-stream.tsv" > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/native.stderr"
grep -Fx 'scenarios=12 streams=72/72 safe_queries=216 safe_differential=216/216 high_n_queries=72 high_n_valid=72/72 invalid_production=216/216 invalid_legacy=216/216 invalid_stream=2/2 unexpected=0' "$ev/native.stdout"
timeout 120s python3 docs/stage27_short_rejection_oracle.py verify "$ev" | tee "$ev/summary.txt"
grep -Fx 'streams=72 safe_queries=216 safe_differential=216/216 high_n_queries=72 high_n_valid=72/72 legacy_high_n_rejections=37/72 max_legacy_K=170099574147693772611658117616551289067 invalid_production=216/216 invalid_legacy=216/216 invalid_stream=2/2 unexpected=0' "$ev/summary.txt"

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
echo 'Stage27 PATCH13 O(1) short rejection and Stage25/26 regression PASS.'
