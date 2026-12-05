#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"

mkdir -p build/stage20/native evidence/stage20
ev=evidence/stage20
parent='bdbff4c7799545378c7f9ce53488e73c92434fd3'
accepted_commit='e3136a6370c5ddf1f8bbfbfc81644e15541fba8d'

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
  '.github/workflows/stage20-native-object-pascal.yml' \
  'DEVELOPMENT_STAGE.md' \
  'docs/STAGE20_DISCOVERY10_BOWL_SIMULTANEOUS_COMMIT_20261204.md' \
  'docs/stage20_bowl_simultaneous_commit_oracle.py' \
  'test/Stage20BowlCommitAdapters.pas' \
  'test/build_and_run_stage20_bowl_simultaneous_commit.sh' \
  'test/stage20_bowl_simultaneous_commit_probe.pas' | LC_ALL=C sort)"
actual_paths="$(git diff --name-only "$parent" "$accepted_commit" | LC_ALL=C sort)"
printf '%s\n' "$actual_paths" > "$ev/changed-paths.txt"
test "$actual_paths" = "$expected_paths"

test "$(git rev-parse "$parent:src/PastafariCalendar.pas")" = '99d02ff052590614a7ca9ab4ee1232cb357e2974'
test "$(git rev-parse "$parent:test/NormativeOracle.pas")" = 'cccddafdf05bc2eb409b060e6f873331b9e24d49'
git diff --quiet "$parent" "$accepted_commit" -- \
  src/PastafariCalendar.pas src/BigInt.pas test/NormativeOracle.pas \
  test/stage19_position_bowl_id_probe.pas test/build_and_run_stage19_position_bowl_id.sh \
  docs/stage19_position_bowl_id_oracle.py docs/STAGE19_PATCH09_POSITION_BOWL_ID_20261204.md \
  test/Stage18SeededLegacy.pas test/stage18_position_bowl_id_probe.pas \
  test/build_and_run_stage18_position_bowl_id.sh docs/stage18_position_bowl_id_oracle.py
printf '%s\n' 'PRODUCTION_AND_STAGE19_SCOPE_GUARD=PASS' | tee "$ev/static-scope-guard.txt"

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
  -FU"$PWD/build/stage20/native" -FE"$PWD/build/stage20/native" \
  test/stage20_bowl_simultaneous_commit_probe.pas 2>&1 \
  | tee "$ev/compile.log"

set +e
timeout 180s build/stage20/native/stage20_bowl_simultaneous_commit_probe \
  "$ev/native_inputs.tsv" "$ev/native.tsv" "$ev/native_canonical.tsv" \
  > "$ev/native.stdout" 2> "$ev/native.stderr"
rc=$?
set -e
printf '%s\n' "$rc" | tee "$ev/native-exit.txt"
test "$rc" -eq 0
test ! -s "$ev/native.stderr"
grep -Fx 'scenarios=12 events=552 cells=3312 stage19_next_checks=3312 seeded_red=3300 seeded_match=12 canonical_final=72/72 unexpected=0' "$ev/native.stdout"

timeout 120s python3 docs/stage20_bowl_simultaneous_commit_oracle.py verify "$ev" \
  | tee "$ev/summary.txt"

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
(root / "zip-crc.txt").write_text(
    f"ZIP_TESTZIP=PASS\nZIP_MEMBERS={len(members)}\nSTRICT_UTF8=PASS\n",
    encoding="utf-8",
)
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
echo 'Stage20 DISCOVERY10 exact Native snapshot-vs-sequential differential PASS.'
