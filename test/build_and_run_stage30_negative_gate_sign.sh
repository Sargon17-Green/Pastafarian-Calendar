#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(git rev-parse --show-toplevel)"
mkdir -p build/stage30/native evidence/stage30
ev=evidence/stage30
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
test "$(git rev-parse HEAD:src/BigInt.pas)" = '6f7333e514a0dc2d6af0f0cbaaade230f372f189'
test "$(git rev-parse HEAD:test/NormativeOracle.pas)" = 'cccddafdf05bc2eb409b060e6f873331b9e24d49'
git diff --check "$actual_parent" HEAD
git diff --quiet "$actual_parent" HEAD -- src/BigInt.pas src/PastafariCalendar.pas test/NormativeOracle.pas
printf '%s\n' 'LIVE_BIGINT_NEGATIVE_GATE_SOURCE_LOCK=PASS' | tee "$ev/source-lock.txt"
fpc -iV | tee "$ev/fpc-version.txt"
python3 -m py_compile docs/stage30_negative_gate_sign_oracle.py
timeout 120s fpc -B -Mobjfpc -Sh -Cr -Co -Fu"$PWD/src" -Fu"$PWD/test" -FU"$PWD/build/stage30/native" -FE"$PWD/build/stage30/native" test/stage30_negative_gate_sign_probe.pas 2>&1 | tee "$ev/compile.log"
build/stage30/native/stage30_negative_gate_sign_probe > "$ev/actual.tsv"
set +e
build/stage30/native/stage30_negative_gate_sign_probe --negative-gate-red > "$ev/negative-gate-red.log" 2>&1
red_rc=$?
set -e
printf '%s\n' "$red_rc" | tee "$ev/negative-gate-red-exit.txt"
if [[ "$red_rc" -eq 0 ]]; then echo 'EXPECTED_RED_MISSING' >&2; exit 1; fi
grep -Fq 'ERangeError' "$ev/negative-gate-red.log"
python3 docs/stage30_negative_gate_sign_oracle.py --actual "$ev/actual.tsv" --red-exit "$ev/negative-gate-red-exit.txt" --red-log "$ev/negative-gate-red.log" --out "$ev/expected.tsv" --summary "$ev/oracle-summary.txt" --diff "$ev/oracle-diff.tsv"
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
