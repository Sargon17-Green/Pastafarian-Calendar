#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT

python3 test/weaving_reachability_oracle.py
python3 test/weaving_small_exact_oracle.py
python3 test/weaving_prefix_transfer.py
python3 test/weaving_prefix_batch.py
python3 test/weaving_incremental_states.py
python3 test/weaving_extreme_ranks.py
timeout --signal=TERM --kill-after=5s 30s python3 test/weaving_dual_adjoint.py
timeout --signal=TERM --kill-after=5s 30s python3 test/weaving_sparse_dual.py
timeout --signal=TERM --kill-after=5s 30s python3 test/weaving_sparse_kernel_differential.py
# Діагностика обмеженої вибірки фактичних рішень щодо медіани. Прийняття цілого року не перевіряється.
timeout --signal=TERM --kill-after=5s 65s python3 -u test/weaving_sparse_median_profile.py

# Скінченні дослідницькі перевірки Chapel із --fast не зараховуються для прийняття.
printf '%s\n' 'YEAR_BOUNDARY_RESEARCH_BUILD_MODE=--fast_RESEARCH_ONLY_NOT_ACCEPTANCE'
timeout --signal=TERM --kill-after=5s 120s \
  chpl --fast -M src -M test test/year_boundary_probe.chpl \
  -o "$tmpdir/year_boundary_probe_research"
set +e
timeout --signal=TERM --kill-after=5s 120s \
  "$tmpdir/year_boundary_probe_research" --researchOnly=true \
  >"$tmpdir/research.log" 2>&1
research_rc=$?
set -e
cat "$tmpdir/research.log"
if [ "$research_rc" -ne 0 ] || ! grep -Fxq 'YEAR_BOUNDARY_RESEARCH_ONLY_RESULT=PASS' "$tmpdir/research.log"; then
  printf 'YEAR_BOUNDARY_RESEARCH_ONLY_EXIT=%s\n' "$research_rc"
  exit 1
fi

# Лише дослідницька діагностика. Межу 240 с і критерії прийняття збережено.
# Фіксуємо процесорний і реальний час та за наявності показники обмеження ресурсів cgroup.
# Відсутність системних показників не повинна впливати на код завершення проби.
run_checked_timed() {
  local label="$1" output="$2" rc
  shift 2
  local TIMEFORMAT="YEAR_BOUNDARY_${label}_TIMING real=%R user=%U sys=%S cpu=%P"
  for metric in cpu.max cpu.stat memory.events; do
    if [[ -r "/sys/fs/cgroup/$metric" ]]; then
      printf 'YEAR_BOUNDARY_%s_BEFORE_%s\n' "$label" "$metric"
      cat "/sys/fs/cgroup/$metric" || true
    fi
  done
  { time timeout --signal=TERM --kill-after=5s 240s "$@" >"$output" 2>&1; } 2>"$output.timing"
  rc=$?
  cat "$output.timing" || true
  for metric in cpu.max cpu.stat memory.events; do
    if [[ -r "/sys/fs/cgroup/$metric" ]]; then
      printf 'YEAR_BOUNDARY_%s_AFTER_%s\n' "$label" "$metric"
      cat "/sys/fs/cgroup/$metric" || true
    fi
  done
  return "$rc"
}

compile_checked() {
  local label="$1" source="$2" binary="$3"
  local timing="$tmpdir/$label.compile.os-time" output="$tmpdir/$label.compile.log" rc
  set +e
  /usr/bin/time -f '%e %U %S %M %x' -o "$timing" timeout --signal=TERM --kill-after=5s 120s \
    chpl -M src -M test "$source" -o "$binary" >"$output" 2>&1
  rc=$?
  set -e
  printf 'YEAR_BOUNDARY_%s_COMPILE_EXIT=%s\n' "$label" "$rc"
  if [[ -f "$timing" ]]; then printf 'YEAR_BOUNDARY_%s_COMPILE_OS_TIME=' "$label"; cat "$timing"; fi
  if [[ "$rc" -ne 0 ]]; then cat "$output"; return "$rc"; fi
}
run_checked_timed() {
  local label="$1" output="$2" seconds="$3" rc
  shift 3
  for metric in cpu.max cpu.stat memory.events; do
    if [[ -r "/sys/fs/cgroup/$metric" ]]; then printf 'YEAR_BOUNDARY_%s_BEFORE_%s\n' "$label" "$metric"; cat "/sys/fs/cgroup/$metric" || true; fi
  done
  set +e
  python3 test/run_checked_resource_gate.py --label "$label" --stdout "$output" --seconds "$seconds" --max-rss-kib 524288 -- "$@"
  rc=$?
  set -e
  if [[ -f "$output.resource.json" ]]; then cat "$output.resource.json"; fi
  if [[ -f "$output.os-time" ]]; then printf 'YEAR_BOUNDARY_%s_OS_TIME=' "$label"; cat "$output.os-time"; fi
  for metric in cpu.max cpu.stat memory.events; do
    if [[ -r "/sys/fs/cgroup/$metric" ]]; then printf 'YEAR_BOUNDARY_%s_AFTER_%s\n' "$label" "$metric"; cat "/sys/fs/cgroup/$metric" || true; fi
  done
  return "$rc"
}
printf '%s\n' 'YEAR_BOUNDARY_CHECKED_KERNEL_BUILD_MODE=CHECKED'
compile_checked KERNELS test/year_boundary_probe.chpl "$tmpdir/year_boundary_structure_checked"
set +e
run_checked_timed KERNELS "$tmpdir/kernels.log" 120 "$tmpdir/year_boundary_structure_checked" --researchOnly=true
kernels_rc=$?
set -e
cat "$tmpdir/kernels.log"
if [[ "$kernels_rc" -eq 0 ]] && ! grep -Fxq 'YEAR_BOUNDARY_CHECKED_PRODUCTION_KERNELS=PASS' "$tmpdir/kernels.log"; then kernels_rc=1; fi
printf 'YEAR_BOUNDARY_CHECKED_KERNEL_EXIT=%s\n' "$kernels_rc"

printf '%s\n' 'YEAR_BOUNDARY_STRUCTURE_BUILD_MODE=CHECKED'
set +e
run_checked_timed STRUCTURE "$tmpdir/structure.log" 240 "$tmpdir/year_boundary_structure_checked" --structureOnly=true
structure_rc=$?
set -e
cat "$tmpdir/structure.log"
if [[ "$structure_rc" -eq 0 ]] && ! grep -Fxq 'YEAR_BOUNDARY_STRUCTURE_RESULT=PASS' "$tmpdir/structure.log"; then structure_rc=1; fi
printf 'YEAR_BOUNDARY_CHECKED_STRUCTURE_EXIT=%s\n' "$structure_rc"
if [[ "$structure_rc" -eq 0 ]]; then
  python3 test/weaving_production_integration_evidence.py --structure-log "$tmpdir/structure.log" \
    --reference-json test/weaving_production_reference.json --source-sha "$(git rev-parse HEAD)"
fi

printf '%s\n' 'YEAR_BOUNDARY_API_BUILD_MODE=CHECKED'
compile_checked API test/calendar_date_api_probe.chpl "$tmpdir/calendar_date_api_checked"
set +e
run_checked_timed API "$tmpdir/api.log" 240 "$tmpdir/calendar_date_api_checked"
api_rc=$?
set -e
cat "$tmpdir/api.log"
if [[ "$api_rc" -eq 0 ]] && ! grep -Fxq 'YEAR_BOUNDARY_CALENDAR_DATE_API_RESULT=PASS' "$tmpdir/api.log"; then api_rc=1; fi
printf 'YEAR_BOUNDARY_CHECKED_API_EXIT=%s\n' "$api_rc"
if [[ "$kernels_rc" -ne 0 || "$structure_rc" -ne 0 || "$api_rc" -ne 0 ]]; then
  printf '%s\n' 'YEAR_BOUNDARY_PROBE_RESULT=NOT_ACCEPTED'
  exit 1
fi
python3 test/compare_calendar_date_results.py "$tmpdir/structure.log" "$tmpdir/api.log"
printf '%s\n' 'YEAR_BOUNDARY_PROBE_RESULT=PASS'
