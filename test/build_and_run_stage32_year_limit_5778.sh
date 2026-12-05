#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage32/native evidence/stage32
ev=evidence/stage32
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

test "$(git rev-parse HEAD:test/NormativeCalendarOracle.pas)" = '788d9b94da05991b764ade65ed6c4734e955c345'
test "$(git rev-parse HEAD:test/NormativeOracle.pas)" = 'cccddafdf05bc2eb409b060e6f873331b9e24d49'
test "$(git rev-parse HEAD:src/PastafariCalendar.pas)" = 'f5d6d86a1ed5a6726f5c0bd464b88e35bc127105'
test "$(git rev-parse HEAD:src/BigInt.pas)" = '6f7333e514a0dc2d6af0f0cbaaade230f372f189'
git diff --check "$actual_parent" HEAD
git diff --quiet "$actual_parent" HEAD -- src/BigInt.pas src/BigIntSigned.pas src/PastafariCalendar.pas test/NormativeOracle.pas test/NormativeCalendarOracle.pas
printf '%s\n' 'STAGE32_LEGACY_SOURCE_LOCK=PASS' | tee "$ev/source-lock.txt"

bash test/build_and_run_stage31_signed_division.sh

fpc -iV | tee "$ev/fpc-version.txt"
test "$(cat "$ev/fpc-version.txt")" = '3.2.2'
python3 -m py_compile docs/stage32_year_limit_5778_oracle.py
timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co -gl -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage32/native" -FE"$PWD/build/stage32/native" test/stage32_year_limit_5778_probe.pas 2>&1 | tee "$ev/compile.log"
set +e
timeout 60s build/stage32/native/stage32_year_limit_5778_probe > "$ev/actual.tsv" 2> "$ev/legacy-runtime.log"
legacy_exit=$?
set -e
printf 'legacy_calendar_date_exit=%s\n' "$legacy_exit" | tee "$ev/legacy-runtime-exit.txt"
if [[ "$legacy_exit" -ne 0 ]]; then
  cat "$ev/legacy-runtime.log"
  exit "$legacy_exit"
fi

if timeout 60s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage32/native" -FE"$PWD/build/stage32/native" test/stage32_expected_red_production_year_api.pas > "$ev/expected-red.log" 2>&1; then
  echo 'PRODUCTION_YEAR_API_UNEXPECTED_GREEN' | tee "$ev/expected-red-result.txt"
  exit 1
fi
grep -q 'Identifier not found "CalendarDate"' "$ev/expected-red.log"
echo 'PRODUCTION_YEAR_API_EXPECTED_RED=PASS;MISSING_CalendarDate' | tee "$ev/expected-red-result.txt"

python3 docs/stage32_year_limit_5778_oracle.py --actual "$ev/actual.tsv" --legacy-source test/NormativeCalendarOracle.pas --production-source src/PastafariCalendar.pas --summary "$ev/oracle-summary.txt" --diff "$ev/oracle-diff.tsv"

python3 - "$ev" <<'PYZIP'
from pathlib import Path
import hashlib, sys, zipfile
root = Path(sys.argv[1])
excluded = {'manifest.sha256', 'bundle.zip', 'artifact.sha256', 'zip-crc.txt'}
members = sorted(p for p in root.rglob('*') if p.is_file() and p.name not in excluded)
manifest = ''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root).as_posix()}\n' for p in members)
(root / 'manifest.sha256').write_text(manifest, encoding='utf-8')
bundle = root / 'bundle.zip'
with zipfile.ZipFile(bundle, 'w', compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(root.rglob('*')):
        if p.is_file() and p != bundle and p.name not in {'artifact.sha256', 'zip-crc.txt'}:
            z.write(p, p.relative_to(root).as_posix())
with zipfile.ZipFile(bundle) as z:
    bad = z.testzip()
    count = len(z.namelist())
if bad is not None:
    raise SystemExit(f'ZIP_CRC_FAIL={bad}')
(root / 'zip-crc.txt').write_text(f'PASS members={count}\n', encoding='utf-8')
(root / 'artifact.sha256').write_text(hashlib.sha256(bundle.read_bytes()).hexdigest() + '  bundle.zip\n', encoding='utf-8')
print(f'BUNDLE_CRC=PASS members={count}')
print(f'BUNDLE_SHA256={hashlib.sha256(bundle.read_bytes()).hexdigest()}')
PYZIP
