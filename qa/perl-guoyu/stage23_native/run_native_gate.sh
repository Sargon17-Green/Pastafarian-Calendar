#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p results

if [[ -n "${STAGE23_RESUME_FROM_SHA:-}" ]]; then
  [[ -f results/environment.txt ]] || { echo "æ‰¾ä¸åˆ°å‰æ¬¡ Native Artifact çš„ç’°å¢ƒæ”¶æ“š" >&2; exit 4; }
  [[ -f results/source_lock.out && -f results/source_lock.err ]] || { echo "æ‰¾ä¸åˆ°å‰æ¬¡ä¾†æºé–æ”¶æ“š" >&2; exit 4; }
  grep -Fqx "GitHub SHAï¼š${STAGE23_RESUME_FROM_SHA}" results/environment.txt || { echo "å‰æ¬¡ Artifact çš„ SHA ä¸ç¬¦" >&2; exit 4; }
  [[ ! -s results/source_lock.err ]] || { echo "å‰æ¬¡ä¾†æºé– stderr éç©º" >&2; exit 4; }
  [[ "$(grep -c ': OK$' results/source_lock.out)" -eq 9 ]] || { echo "å‰æ¬¡ä¾†æºé–æ”¶æ“šä¸å®Œæ•´" >&2; exit 4; }
  cp results/environment.txt results/resumed_from_environment.txt
  cp results/source_lock.out results/resumed_from_source_lock.out
  cp results/source_lock.err results/resumed_from_source_lock.err
fi

{
  echo "å°ˆæ¡ˆï¼šPC-BRANCH-PERL-GUOYU"
  echo "åˆ†æ”¯ï¼šPerl+åœ‹èª"
  echo "GitHub SHAï¼š${GITHUB_SHA:-æœ¬æ©Ÿæœªæä¾›}"
  echo "Perlï¼š$(perl -e 'print $^V')"
  echo "é–‹å§‹ï¼š$(date -u +%FT%TZ)"
  if [[ -n "${STAGE23_RESUME_FROM_SHA:-}" ]]; then
    echo "æ¢å¾©ä¾†æº SHAï¼š${STAGE23_RESUME_FROM_SHA}"
    echo "æ¢å¾©ä¾†æº runï¼š${STAGE23_RESUME_FROM_RUN_ID:-æœªæä¾›}"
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
  run_limited "${name}_candidate_rank" perl -Ilib stage23_candidate_probe.pl˜[šÈ‰›Ùš[Hˆœ™\İ[ËÉÛ˜[Y_KÛÜ™‚ˆÖÈ‰
ˆY	×—‰Èœ™\İ[ËÉÛ˜[Y_WØØ[™Y]WÜ˜[šË›İ]ŠHˆOH‰ZYˆWBˆÖÈH\Èœ™\İ[ËÉÛ˜[Y_WØØ[™Y]WØÛİ[™\œˆˆWBˆÖÈH\Èœ™\İ[ËÉÛ˜[Y_WØØ[™Y]Wİ[œ˜[šË™\œˆˆWBˆÖÈH\Èœ™\İ[ËÉÛ˜[Y_WØØ[™Y]WÜ˜[šË™\œˆˆWBˆš[ˆ	É\Èİ[I\ÈZYWÜ˜[šÏI\ÈTÔ×‰È‰˜[YHˆ‰Ø[™Y]Wİİ[ˆ‰ZYˆˆ™\İ[ËÜ›Ùš[WÜİ[[X\KŸB‚œ[—Ü›Ùš[HYØXŞLLŞLˆˆY\Âœ[—Ü›Ùš[HZ^YMMˆŒËËËËËËËËËËËËËMÈˆY\Âœ[—Ü›Ùš[HX^\™[˜LLŞMˆŒËKKKKKÈˆ›Â‚˜˜\Ú‹Ü[—Ø[ÜLËœÚ‚ÂˆXÚÂˆXÚÈ¹c§ùå'újeù¥-¹íd9§§;ï&”TÔÈ‚ˆXÚÈ¹­íùd";ï#ùë¥ú(døà z""¹âbLğåÍL¸à LM0åÍM¹­íùd"8à y§ 9i)Ø\™[˜ycâØ][[ŒM9ajŒ9b!¹âaùgaùmì¹k£9¢$8à ˆ‚ˆXÚÈ¹íd9§gûï&‰
]H]H
ÉQ•	UŠH‚ŸHˆ™\İ[ËÔÕSSPT–K›Y