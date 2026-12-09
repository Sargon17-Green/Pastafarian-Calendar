#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p results

if [[ -n "${STAGE23_RESUME_FROM_SHA:-}" ]]; then
  [[ -f results/environment.txt ]] || { echo "找不到前次 Native Artifact 的環境收據" >&2; exit 4; }
  [[ -f results/source_lock.out && -f results/source_lock.err ]] || { echo "找不到前次來源鎖收據" >&2; exit 4; }
  grep -Fqx "GitHub SHA：${STAGE23_RESUME_FROM_SHA}" results/environment.txt || { echo "前次 Artifact 的 SHA 不符" >&2; exit 4; }
  [[ ! -s results/source_lock.err ]] || { echo "前次來源鎖 stderr 非空" >&2; exit 4; }
  [[ "$(grep -c ': OK$' results/source_lock.out)" -eq 9 ]] || { echo "前次來源鎖收據不完整" >&2; exit 4; }
  cp results/environment.txt results/resumed_from_environment.txt
  cp results/source_lock.out results/resumed_from_source_lock.out
  cp results/source_lock.err results/resumed_from_source_lock.err
fi

{
  echo "專案：PC-BRANCH-PERL-GUOYU"
  echo "分支：Perl+國語"
  echo "GitHub SHA：${GITHUB_SHA:-本機未提供}"
  echo "Perl：$(perl -e 'print $^V')"
  echo "開始：$(date -u +%FT%TZ)"
  if [[ -n "${STAGE23_RESUME_FROM_SHA:-}" ]]; then
    echo "恢復來源 SHA：${STAGE23_RESUME_FROM_SHA}"
    echo "恢復來源 run：${STAGE23_RESUME_FROM_RUN_ID:-未提供}"
  fi
} > results/environment.txt

sha256sum -c SOURCE_SHA256SUMS > results/source_lock.out 2> results/source_lock.err
perl -Ilib -c lib/Pastafari/Monster/WeavingPrimitive.pm > results/syntax_candidate.out 2> results/syntax_candidate.err
perl -c stage23_forward_oracle.pl > results/syntax_oracle.out 2> results/syntax_oracle.err
perl -Ilib -c stage23_candidate_probe.pl > results/syntax_probe.out 2> results/syntax_probe.err
perl -Ilib -c catalan14_shard.pl > results/syntax_shard.out 2> results/syntax_shard.err

run_limited() {
  local name="$1"; shift
  local rc
  set +e
  (
    ulimit -v 393216
    ulimit -c 0
    /usr/bin/time -f 'elapsed=%e RSS_KiB=%M exit=%x' -o "results/${name}.time" timeout -k 5s 120s "$@"
  ) > "results/${name}.out" 2> "results/${name}.err"
  rc=$?
  set -e
  printf '%s\n' "$rc" > "results/${name}.exit"
  [[ "$rc" -eq 0 ]]
}

run_limited preflight perl ../stage23_discovery_preflight.pl
grep -Fq 'BOUND=211400621135291847714750594140071941494784000000000 DIGITS=51' results/preflight.out
grep -Fq 'ARENA=12106881' results/preflight.out
grep -Fq 'CATALAN14=2674440' results/preflight.out
grep -Fq 'DISCOVERY_PREFLIGHT_PASS' results/preflight.out

run_limited mixed_arithmetic prove -Ilib -v stage23_mixed_legacy.t stage23_arithmetic.t
grep -Fq 'All tests successful' results/mixed_arithmetic.out
grep -Fq 'Files=2, Tests=3705' results/mixed_arithmetic.out

run_profile() {
  local name="$1"
  local profile="$2"
  local oracle_count_first="$3"
  local oracle_total=""
  if [[ "$oracle_count_first" == "yes" ]]; then
    run_limited "${name}_oracle_count" env STAGE23_ORACLE_PROFILE="$profile" perl stage23_forward_oracle.pl count
    oracle_total="$(tr -d '\r\n' < "results/${name}_oracle_count.out")"
  fi
  run_limited "${name}_candidate_count" perl -Ilib stage23_candidate_probe.pl count "$profile"
  local candidate_total
  candidate_total="$(tr -d '\r\n' < "results/${name}_candidate_count.out")"
  if [[ "$oracle_count_first" == "yes" ]]; then
    [[ "$candidate_total" == "$oracle_total" ]]
  else
    oracle_total="$candidate_total"
  fi
  local mid
  mid="$(perl -MMath::BigInt -e 'my $n=Math::BigInt->new(shift); $n->badd(1)->bdiv(2); print $n->bstr' "$candidate_total")"
  run_limited "${name}_candidate_unrank" perl -Ilib stage23_candidate_probe.pl unrank "$profile" "$mid"
  cp "results/${name}_candidate_unrank.out" "results/${name}.word"
  run_limited "${name}_oracle_lex" env STAGE23_ORACLE_PROFILE="$profile" perl stage23_forward_oracle.pl lex "results/${name}.word"
  local lex_total lex_rank
  lex_total="$(sed -n '1p' "results/${name}_oracle_lex.out")"
  lex_rank="$(sed -n 's/^lexical_ordinal=//p' "results/${name}_oracle_lex.out")"
  [[ "$lex_total" == "$candidate_total" ]]
  [[ "$lex_rank" == "$mid" ]]
  run_limited "${name}_candidate_rank" perl -Ilib stage23_candidate_probe.pl rank "$profile" "results/${name}.word"
  [[ "$(tr -d '\r\n' < "results/${name}_candidate_rank.out")" == "$mid" ]]
  [[ ! -s "results/${name}_candidate_count.err" ]]
  [[ ! -s "results/${name}_candidate_unrank.err" ]]
  [[ ! -s "results/${name}_candidate_rank.err" ]]
  printf '%s total=%s middle_rank=%s PASS\n' "$name" "$candidate_total" "$mid" >> results/profile_summary.txt
}

run_profile legacy13x52 "4,4,4,4,4,4,4,4,4,4,4,4,4" yes
run_profile mixed14x56 "3,3,3,3,3,3,3,3,3,3,3,3,3,17" yes
run_profile maxarena13x56 "3,4,4,4,5,5,5,5,5,5,4,4,3" no

bash ./run_all_q3.sh 2
{
  echo
  echo "原生驗收結果：PASS"
  echo "混合／算術、舊版13×52、14×56混合、最大arena及Catalan14全2048分片均已完成。"
  echo "結束：$(date -u +%FT%TZ)"
} >> results/SUMMARY.md
