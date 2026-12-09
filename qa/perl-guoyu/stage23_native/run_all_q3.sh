#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
workers="${1:-2}"
[[ "$workers" =~ ^[1-4]$ ]] || { echo "工作程序數必須介於1至4" >&2; exit 2; }
mkdir -p results
if compgen -G 'results/[0-9]*.exit' >/dev/null; then
  echo "結果目錄已有分片收據，拒絕重複執行" >&2
  exit 3
fi
set +e
seq 0 2047 | xargs -r -n1 -P"$workers" bash -c '
  i="$1"
  if bash ./RUN.sh "$i"; then rc=0; else rc=$?; fi
  printf "%s\n" "$rc" > "results/$i.outer_exit"
  exit "$rc"
' _
xargs_rc=$?
set -e
failed=0
total=0
for i in $(seq 0 2047); do
  lo=$((2674440 * i / 2048 + 1))
  hi=$((2674440 * (i + 1) / 2048))
  n=$((hi - lo + 1))
  if [[ ! -f "results/$i.exit" || ! -f "results/$i.outer_exit" || ! -f "results/$i.out" || ! -f "results/$i.err" || ! -f "results/$i.time" ]]; then
    printf '缺少分片收據：%s\n' "$i" >&2
    failed=$((failed + 1))
    continue
  fi
  [[ "$(cat "results/$i.exit")" == "0" ]] || failed=$((failed + 1))
  [[ "$(cat "results/$i.outer_exit")" == "0" ]] || failed=$((failed + 1))
  [[ ! -s "results/$i.err" ]] || failed=$((failed + 1))
  grep -Fq "SHARD=$i SHARDS=2048 LO=$lo HI=$hi ORDINALS=$n RANK=$n UNRANK=$n" "results/$i.out" || failed=$((failed + 1))
  grep -Fq "RESULT=PASS" "results/$i.out" || failed=$((failed + 1))
  grep -Fq "exit=0" "results/$i.time" || failed=$((failed + 1))
  total=$((total + n))
done
printf 'Q3_SHARDS=2048 TOTAL_ORDINAL_PAIRS=%d XARGS_EXIT=%d FAILURES=%d\n' "$total" "$xargs_rc" "$failed" | tee results/q3_native_summary.txt
if [[ "$total" -ne 2674440 || "$failed" -ne 0 || "$xargs_rc" -ne 0 ]]; then
  exit 1
fi
echo 'FULL_Q3_NATIVE_PASS=2048/2048'
