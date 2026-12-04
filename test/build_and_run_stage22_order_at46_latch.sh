#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"

mkdir -p build/stage22/native evidence/stage22
ev=evidence/stage22
parent='20e60b0f7d75acf41bf5eea3c10e4826b2b3002a'
source_blob='62305265733ba23640a7f47084a23c1ddfad26d9'
normative_blob='cccddafdf05bc2eb409b060e6f873331b9e24d49'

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
expected_paths="$(printf '%s\n' \
  '.github/workflows/stage22-native-object-pascal.yml' \
  'docs/STAGE22_DISCOVERY11_ORDER_AT46_LATCH_20261204.md' \
  'docs/stage22_order_at46_latch_oracle.py' \
  'test/build_and_run_stage22_order_at46_latch.sh' \
  'test/stage22_order_at46_latch_probe.pas' | LC_ALL=C sort)"
actual_paths="$(git diff --name-only "$parent" HEAD | LC_ALL=C sort)"
printf '%s\n' "$actual_paths" > "$ev/changed-paths.txt"
test "$actual_paths" = "$expected_paths"
test "$(git rev-parse "$parent:src/PastafariCalendar.pas")" = "$source_blob"
test "$(git rev-parse HEAD:src/PastafariCalendar.pas)" = "$source_blob"
test "$(git rev-parse "$parent:test/NormativeOracle.pas")" = "$normative_blob"
git diff --quiet "$parent" HEAD -- \
  src/PastafariCalendar.pas test/NormativeOracle.pas src/BigInt.pas \
  test/Stage20BowlCommitAdapters.pas test/stage20_bowl_simultaneous_commit_probe.pas \
  test/build_and_run_stage20_bowl_simultaneous_commit.sh \
  docs/stage20_bowl_simultaneous_commit_oracle.py \
  docs/STAGE20_DISCOVERY10_BOWL_SIMULTANEOUS_COMMIT_20261204.md \
  test/stage21_bowl_simultaneous_commit_probe.pas \
  test/build_and_run_stage21_bowl_simultaneous_commit.sh \
  docs/STAGE21_PATCH10_BOWL_SIMULTANEOUS_COMMIT_20261204.md \
  test/stage19_position_bowl_id_probe.pas docs/stage19_position_bowl_id_oracle.py
printf '%s\n' 'STAGE21_PRODUCTION_AND_ALL_ACCEPTED_ORACLES_UNCHANGED=PASS' | tee "$ev/static-scope-guard.txt"

fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = '3.2.2'
python3 --version | tee "$ev/python-version.txt"
python3 -m py_compile docs/stage20_bowl_simultaneous_commit_oracle.py docs/stage22_order_at46_latch_oracle.py
ulimit -v 1048576
ulimit -t 240

mkdir -p "$ev/stage20-inputs"
timeout 90s python3 docs/stage20_bowl_simultaneous_commit_oracle.py generate "$ev/stage20-inputs" \
  | tee "$ev/stage20-input-generation.txt"
timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co \
  -Fu"$PWD/src" -Fu"$PWD/test" \
  -FU"$PWD/build/stage22/native" -FE"$PWD/build/stage22/native" \
  test/stage22_order_at46_latch_probe.pas 2>&1 | tee "$ev/compile.log"
set +e
timeout 180s build/stage22/native/stage22_order_at46_latch_probe \
  "$ev/stage20-inputs/oracle_inputs.tsv" "$ev/native.tsv" \
  > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/native.stderr"
grep -Fx 'scenarios=12 bowls=72 production_latch=12/12 live_legacy_latch=12/12 production_next=72/72 legacy_next=72/72 poststir_final=72/72 unexpected=0' "$ev/native.stdout"
timeout 120s python3 docs/stage22_order_at46_latch_oracle.py verify "$ev" | tee "$ev/summary.txt"

python3 - "$ev" <<'PYZIP'
from pathlib import Path
import sys, zipfile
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
(root/'zip-crc.txt').write_text(f'ZIP_TESTZIP=PASS\nZIP_MEMBERS={len(members)}\nSTRICT_UTF8=PASS\n',encoding='utf-8')
PYZIP
(
  cd "$ev"
  find . -type f ! -name 'manifest.sha256' ! -name 'sha256.txt' -printf '%P\0' | sort -z | xargs -0 sha256sum > manifest.sha256
  sha256sum -c manifest.sha256
  sha256sum manifest.sha256 > sha256.txt
)
cat "$ev/zip-crc.txt"
cat "$ev/sha256.txt"
echo 'Stage22 DISCOVERY11 order-at-drop46 latch and expected-red contrast PASS.'
