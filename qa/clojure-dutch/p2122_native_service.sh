#!/usr/bin/env bash
set -euo pipefail
mode="$1"
evidence="$2"
shift 2
case "$mode" in
  oracle|native) ;;
  *) exit 91 ;;
esac
mkdir -p "$evidence"
cgrel="$(awk -F: '$1=="0" && $2=="" {print $3}' /proc/self/cgroup)"
test -n "$cgrel"
test "$cgrel" != /
cg="/sys/fs/cgroup$cgrel"
snapshot() {
  for key in memory.max memory.swap.max cpu.max pids.max memory.current memory.peak memory.events cpu.stat; do
    printf '%s:\n' "$key"
    cat "$cg/$key"
  done
}
snapshot | tee "$evidence/live-before.txt"
test "$(cat "$cg/memory.max")" = 805306368
test "$(cat "$cg/memory.swap.max")" = 0
test "$(cat "$cg/pids.max")" = 128
read -r quota period < "$cg/cpu.max"
test "$quota" != max
test "$quota" -eq "$((2*period))"
set +e
/usr/bin/time -v "$@" 2>&1 | tee "$evidence/$mode.log"
rc=$?
set -e
snapshot | tee "$evidence/live-after.txt"
printf '%s_EXIT=%s\n' "$mode" "$rc" | tee "$evidence/exit.txt"
test "$rc" = 0
test "$(cat "$cg/memory.peak")" -le 805306368
awk '$1=="oom_kill" {if ($2 != 0) exit 1; found=1} END {if (!found) exit 1}' "$cg/memory.events"
if [[ "$mode" == native ]]; then
  grep -Fx 'P2122_V1_NATIVE PASS_CANONICAL_P2122_V1_ONLY' "$evidence/native.log"
fi

