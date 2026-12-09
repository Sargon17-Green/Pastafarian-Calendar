#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
workers="${1:-2}"
[[ "$workers" =~ ^[1-4]$ ]] || { echo "工作程序數必須介於1至4" >&2; exit 2; }
mkdir -p results
todo="$(mktemp)"
trap 'rm -f "$todo"' EXIT

receipt_ok() {
  local i="$1" lo hi n
  lo=$((2674440 * i / 2048 + 1))
  hi=$((2674440 * (i + 1) / 2048))
  n=$((hi - lo + 1))
  [[ -f "results/$i.exit" && -f "results/$i.outer_exit" && -f "results/$i.out" && -f "results/$i.err" && -f "results/$i.time" ]] || return 1
  [[ "$(<"results/$i.exit")" == "0" ]] || return 1
  [[ "$(<"results/$i.outer_exit")" == "0" ]] || return 1
  [[ ! -s "results/$i.err" ]] || return 1
  local output timing
  output="$(<"results/$i.out")"
  timing="$(<"results/$i.time")"
  [[ "$output" == *"SHARD=$i SHARDS=2048 LO=$lo HI=$hi ORDINALS=$n RANK=$n UNRANK=$n"* ]] || return 1
  [[ "$output" == *"RESULT=PASS"* ]] || return 1
  [[ "$timing" == *"exit=0"* ]] || return 1
  return 0
}

verified_existing=0
to_execute=0
invalid_existing=0
for ((i = 0; i < 2048; i++)); do
  if [[ -e "results/$i.exit" || -e "results/$i.outer_exit" ]]; then
    if receipt_ok "$i"; then
      verified_existing=$((verified_existing + 1))
    else
      printf '既有結束碼收據不完整或不合格，拒絕覆寫：%s\n' "$i" >&2
      invalid_existing=$((invalid_existing + 1))
    fi
  else
    printf '%s\n' "$i" >> "$todo"
    to_execute=$((to_execute + 1))
  fi
done
if [[ "$invalid_existing" -ne 0 ]]; then
  printf 'Q3_RESUME_REFUSED=%d\n' "$invalid_existing" | tee results/q3_resume_plan.txt
  exit 4
fi
printf 'Q3_RESUME_VERIFIED=%d Q3_TO_EXECUTE=%d\n' "$verified_existing" "$to_execute" | tee results/q3_resume_plan.txt

set +e
xargs -r -n1 -P"$workers" bash -c '
  i="$1"
  if bash ./RUN.sh "$i"; then rc=0; else rc=$?; fi
  printf "%s\n" "$rc" > "results/$i.outer_exit"
  exit "$rc"
' _ < "$todo"
xargs_rc=$?
set -e

failed=0
total=0
for ((i = 0; i < 2048; i++)); do
  lo=$((2674440 * i / 2048 + 1))
  hi=$((2674440 * (i + 1) / 2048))
  n=$((hi - lo + 1))
  if receipt_ok "$i"; then
    total=$((total + n))
  else
    printf '缺少或不合格的分片收據：%s\n' "$i" >&2
    failed=$((failed + 1))
  fi
done
printf 'Q3_SHARDS=2048 TOTAL_ORDINAL_PAIRS=%d VERIFIED_EXISTING=%d EXECUTED=%d XARGS_EXIT=%d FAILURES=%d\n' "$total" "$verified_existing" "$to_execute" "$xargs_rc" "$failed" | tee results/q3_native_summary.txt
if [[ "$total" -ne 2674440 || "$failed" -ne 0 || "$xargs_rc" -ne 0 ]]; then
  exit 1
fi
echo 'FULL_Q3_NATIVE_PASS=2048/2048'
