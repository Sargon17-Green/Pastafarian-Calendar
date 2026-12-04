#!/usr/bin/env bash
set -euo pipefail
mode="$1"
evidence="$2"
cgrel="$(awk -F: '$1=="0" && $2=="" {print $3}' /proc/self/cgroup)"
test -n "$cgrel"
test "$cgrel" != /
cg="/sys/fs/cgroup$cgrel"
snapshot() {
  for key in memory.max memory.swap.max cpu.max memory.current memory.peak memory.events cpu.stat; do
    printf '%s:\n' "$key"
    cat "$cg/$key"
  done
}
if [[ "$mode" == live ]]; then
  shift 2
  snapshot | tee "$evidence/live-before.txt"
  test "$(cat "$cg/memory.max")" = 805306368
  test "$(cat "$cg/memory.swap.max")" = 0
  read -r quota period < "$cg/cpu.max"
  test "$quota" != max
  test "$quota" -eq "$((2*period))"
  set +e
  /usr/bin/time -v "$@" 2>&1 | tee "$evidence/selector.log"
  rc=$?
  # pipefail ensures nonzero JVM or tee exit is not swallowed.
  set -e
  snapshot | tee "$evidence/live-after.txt"
  printf 'SELECTOR_EXIT=%s\n' "$rc" | tee "$evidence/exit.txt"
  test "$rc" = 0
  grep -Fx 'PASS_SELECTOR_ROOT_TRANSPORT_ONLY; PREFIX_DP=NOT_RUN; DATE_NATIVE=NOT_RUN' "$evidence/selector.log"
  test "$(cat "$cg/memory.peak")" -le 805306368
  awk '$1=="oom_kill" {if ($2 != 0) exit 1; found=1} END {if (!found) exit 1}' "$cg/memory.events"
elif [[ "$mode" == oom ]]; then
  snapshot
  test "$(cat "$cg/memory.max")" = 67108864
  test "$(cat "$cg/memory.swap.max")" = 0
  exec /usr/bin/python3 -c 'a=bytearray(128*1024*1024); print("UNEXPECTED_ALLOCATION",len(a),flush=True)'
elif [[ "$mode" == deadline ]]; then
  snapshot
  exec sleep 30
else
  exit 91
fi
