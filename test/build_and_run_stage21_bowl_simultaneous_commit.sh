#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"

mkdir -p build/stage21/native evidence/stage21
ev=evidence/stage21
parent='e3136a6370c5ddf1f8bbfbfc81644e15541fba8d'
accepted_commit='4d9eb1f8c806e758ac03cd4e35ddaac7d6b6010d'

actual_head="$(git rev-parse HEAD)"
actual_tree="$(git rev-parse HEAD^{tree})"
printf '%s\n' "$actual_head" | tee "$ev/source-sha.txt"
printf '%s\n' "$actual_tree" | tee "$ev/tree-sha.txt"
printf '%s\n' "$parent" | tee "$ev/parent-sha.txt"
gh_sha="$(printenv GITHUB_SHA || true)"
gh_ref="$(printenv GITHUB_REF || true)"
if [[ -n "$gh_sha" ]]; then test "$actual_head" = "$gh_sha"; fi
if [[ -n "$gh_ref" ]]; then test "$gh_ref" = 'refs/heads/Object-Pascal+Português'; fi

git merge-base --is-ancestor "$parent" "$accepted_commit"
git merge-base --is-ancestor "$accepted_commit" HEAD
git diff --check "$parent" "$accepted_commit"
git diff --check HEAD^ HEAD
expected_paths="$(printf '%s\n' \
  '.github/workflows/stage21-native-object-pascal.yml' \
  'docs/STAGE21_PATCH10_BOWL_SIMULTANEOUS_COMMIT_20261204.md' \
  'src/PastafariCalendar.pas' \
  'test/build_and_run_stage21_bowl_simultaneous_commit.sh' \
  'test/build_and_run_stage19_position_bowl_id.sh' \
  'test/stage21_bowl_simultaneous_commit_probe.pas' | LC_ALL=C sort)"
actual_paths="$(git diff --name-only "$parent" "$accepted_commit" | LC_ALL=C sort)"
printf '%s\n' "$actual_paths" > "$ev/changed-paths.txt"
test "$actual_paths" = "$expected_paths"

test "$(git rev-parse "$parent:src/PastafariCalendar.pas")" = '99d02ff052590614a7ca9ab4ee1232cb357e2974'
test "$(git rev-parse "$parent:test/NormativeOracle.pas")" = 'cccddafdf05bc2eb409b060e6f873331b9e24d49'
git diff --quiet "$parent" "$accepted_commit" -- \
  src/BigInt.pas test/NormativeOracle.pas \
  test/Stage20BowlCommitAdapters.pas test/stage20_bowl_simultaneous_commit_probe.pas \
  test/build_and_run_stage20_bowl_simultaneous_commit.sh \
  docs/stage20_bowl_simultaneous_commit_oracle.py \
  docs/STAGE20_DISCOVERY10_BOWL_SIMULTANEOUS_COMMIT_20261204.md \
  .github/workflows/stage20-native-object-pascal.yml \
  test/stage19_position_bowl_id_probe.pas \
  docs/stage19_position_bowl_id_oracle.py docs/STAGE19_PATCH09_POSITION_BOWL_ID_20261204.md \
  test/Stage18SeededLegacy.pas test/stage18_position_bowl_id_probe.pas \
  test/build_and_run_stage18_position_bowl_id.sh docs/stage18_position_bowl_id_oracle.py
numstat="$(git diff --numstat "$parent" "$accepted_commit" -- src/PastafariCalendar.pas)"
printf '%s\n' "$numstat" > "$ev/production-source-numstat.txt"
printf '%s\n' "$numstat" | awk -F '\t' 'NF==3 && $2==0 && $3=="src/PastafariCalendar.pas" {ok=1} END {exit !ok}'
printf '%s\n' 'LEGACY_STAGE19_AND_NORMATIVE_FILES_UNCHANGED=PASS' | tee "$ev/static-scope-guard.txt"

fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = '3.2.2'
python3 --version | tee "$ev/python-version.txt"
python3 -m py_compile docs/stage20_bowl_simultaneous_commit_oracle.py
ulimit -v 1048576
ulimit -t 240

timeout 90s python3 docs/stage20_bowl_simultaneous_commit_oracle.py generate "$ev" \
  | tee "$ev/oracle-generation.txt"
timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co \
  -Fu"$PWD/src" -Fu"$PWD/test" \
  -FU"$PWD/build/stage21/native" -FE"$PWD/build/stage21/native" \
  test/stage21_bowl_simultaneous_commit_probe.pas 2>&1 \
  | tee "$ev/compile.log"

set +e
timeout 180s build/stage21/native/stage21_bowl_simultaneous_commit_probe \
  "$ev/native_inputs.tsv" "$ev/native.tsv" "$ev/native_canonical.tsv" \
  > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/native.stderr"
grep -Fx 'scenarios=12 events=552 cells=3312 production_snapshot_cells=3312 stage19_next_checks=3312 production_internal_next_calls=3312 seeded_red=3300 seeded_match=12 canonical_final=72/72 unexpected=0' "$ev/native.stdout"

timeout 120s python3 docs/stage20_bowl_simultaneous_commit_oracle.py verify "$ev" \
  | tee "$ev/summary.txt"
python3 - "$ev" "$actual_head" <<'PY'
from pathlib import Path
import json, sys
root=Path(sys.argv[1])
summary=json.loads((root/'summary.json').read_text(encoding='utf-8'))
summary.update({
    'stage':'Stage21/PATCH10_BOWL_SIMULTANEOUS_COMMIT',
    'production_api':'PastafariCalendar.ApplyVisibleDropsToBowls',
    'production_snapshot_cells':3312,
    'stage19_apis_retained_and_exercised':3312,
    'stage19_internal_next_calls':3312,
    'exact_sha':sys.argv[2],
    'stage21_native_acceptance':'STAGE21_PATCH10_NATIVE_PASS',
})
(root/'stage21-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
PY

python3 - "$ev" <<'PYZIP'
from pathlib import Path
import sys,zipfile
root=Path(sys.argv[1]); archive=root/'bundle.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as zf:
    for path in sorted(root.rglob('*')):
        if path.is_file() and path.name not in {'bundle.zip','manifest.sha256','sha256.txt','zip-crc.txt'}:
            zf.write(path,path.relative_to(root).as_posix())
with zipfile.ZipFile(archive,'r') as zf:
    bad=zf.testzip()
    if bad is not None: raise SystemExit(f'ZIP_CRC_FAIL={bad}')
    members=zf.namelist()
    for name in members:
        if name.lower().endswith(('.txt','.tsv','.json','.log','.sha256')):
            zf.read(name).decode('utf-8',errors='strict')
(root/'zip-crc.txt').write_text(
    f'ZIP_TESTZIP=PASS\nZIP_MEMBERS={len(members)}\nSTRICT_UTF8=PASS\n',encoding='utf-8')
PYZIP
(
  cd "$ev"
  find . -type f ! -name 'manifest.sha256' ! -name 'sha256.txt' -printf '%P\0' \
    | sort -z | xargs -0 sha256sum > manifest.sha256
  sha256sum -c manifest.sha256
  sha256sum manifest.sha256 > sha256.txt
)
cat "$ev/zip-crc.txt"
cat "$ev/sha256.txt"
echo 'Stage21 PATCH10 production snapshot commit and legacy seeded regression PASS.'
