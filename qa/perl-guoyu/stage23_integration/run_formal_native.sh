#!/usr/bin/env bash
set -Eeuo pipefail

repo_root="$(git rev-parse --show-toplevel)"
cd "$repo_root"

result_dir="qa/perl-guoyu/stage23_integration/results/${GITHUB_RUN_ID:-local}-${GITHUB_RUN_ATTEMPT:-1}"
mkdir -p "$result_dir"
: > "$result_dir/summary.txt"

finish() {
  local rc=$?
  trap - EXIT
  printf 'RUNNER_EXIT=%s\n' "$rc" >> "$result_dir/summary.txt"
  (
    cd "$result_dir"
    find . -maxdepth 1 -type f ! -name SHA256SUMS -print0 |
      sort -z |
      xargs -0 -r sha256sum > SHA256SUMS
  ) || true
  exit "$rc"
}
trap finish EXIT

: "${GITHUB_SHA:?GITHUB_SHA is required}"
test "${GITHUB_REF_NAME:-}" = 'Perl+國語'
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
unset PERL5LIB PERL5OPT || true

{
  printf 'PROJECT_ID=PC-BRANCH-PERL-GUOYU\n'
  printf 'BRANCH=%s\n' "$GITHUB_REF_NAME"
  printf 'GITHUB_SHA=%s\n' "$GITHUB_SHA"
  printf 'HEAD=%s\n' "$(git rev-parse HEAD)"
  printf 'NATIVE_SCOPE=正式來源舊域回歸及擴域驗證\n'
  printf 'CANDIDATE_MODULE_LOADED=NO\n'
} >> "$result_dir/summary.txt"

check_blob() {
  local expected="$1"
  local path="$2"
  local actual
  actual="$(git hash-object "$path")"
  printf 'EXPECTED=%s ACTUAL=%s PATH=%s\n' "$expected" "$actual" "$path" >> "$result_dir/source-lock.txt"
  if [[ "$actual" != "$expected" ]]; then
    printf 'SOURCE_LOCK=FAIL\n' >> "$result_dir/summary.txt"
    exit 21
  fi
}

check_blob "81ffa54a34045e12af76e1f7c02d0160b92e49e0" "lib/Pastafari/Monster/WeavingPrimitive.pm"
check_blob "bf77b36ccd2cb07d72527228ba951826abbbc8d1" "lib/Pastafari/Monster/MonthOccurrence.pm"
check_blob "17f264d3ed980030324d810a1659264fdceedd7e" "t/97_stage23_formal_compatibility.t"
check_blob "4710d0329c3c10a531252dda1974e8140af4f3d1" "qa/perl-guoyu/stage23_native/stage23_mixed_legacy.t"
check_blob "edfcc8a45ce39ccb805c0fe33376cf67ad2e223c" "qa/perl-guoyu/stage23_native/stage23_arithmetic.t"
check_blob "d5687cb717c73d27a241a103d715084119f53e11" "qa/perl-guoyu/stage23_native/stage23_forward_oracle.pl"
check_blob "97796042a726356945c1f41e1b814fbc24fdab67" "qa/perl-guoyu/stage23_native/stage23_candidate_probe.pl"
printf 'SOURCE_LOCK=PASS\n' >> "$result_dir/summary.txt"

perl -MConfig -e 'printf "PERL_VERSION=%s\nIVSIZE=%s\nUVSIZE=%s\n", $^V, $Config{ivsize}, $Config{uvsize}' > "$result_dir/runtime.txt"
perl -e 'exit($^V ge v5.40.0 ? 0 : 1)'
module_path="$(perl -Ilib -MPastafari::Monster::WeavingPrimitive -e 'print $INC{"Pastafari/Monster/WeavingPrimitive.pm"}')"
printf 'LOADED_MODULE=%s\n' "$module_path" >> "$result_dir/runtime.txt"
[[ "$module_path" == "lib/Pastafari/Monster/WeavingPrimitive.pm" ]]
printf 'FORMAL_MODULE_PATH=PASS\n' >> "$result_dir/summary.txt"

perl -CS -Ilib -It/lib -c t/97_stage23_formal_compatibility.t > "$result_dir/syntax.txt" 2>&1
printf 'SYNTAX=PASS\n' >> "$result_dir/summary.txt"

set +e
start_epoch="$(date +%s)"
(
  ulimit -v 393216
  ulimit -c 0
  /usr/bin/time -v -o "$result_dir/time.txt" \
    timeout --signal=TERM --kill-after=5s 120s \
    prove -v -e 'perl -CS -Ilib -It/lib' t/97_stage23_formal_compatibility.t
) > "$result_dir/test.stdout" 2> "$result_dir/test.stderr"
test_rc=$?
end_epoch="$(date +%s)"
set -e

printf 'TEST_EXIT_CODE=%s\nELAPSED_SECONDS=%s\n' "$test_rc" "$((end_epoch - start_epoch))" >> "$result_dir/summary.txt"

if [[ "$test_rc" -eq 0 ]] && grep -q 'Result: PASS' "$result_dir/test.stdout" "$result_dir/test.stderr"; then
  printf 'FORMAL_SOURCE_COMPATIBILITY=PASS\n' >> "$result_dir/summary.txt"
  grep -Eq 'Tests=192([, ]|$)' "$result_dir/test.stdout"
  [[ ! -s "$result_dir/test.stderr" ]]
else
  printf 'FORMAL_SOURCE_NATIVE_REGRESSION=FAIL\n' >> "$result_dir/summary.txt"
  if [[ "$test_rc" -eq 0 ]]; then
    test_rc=1
  fi
  exit "$test_rc"
fi

# 僅從倉庫根目錄載入正式來源；隔離驗收檔案僅用作測試與獨立參照。
qa_dir="qa/perl-guoyu/stage23_native"
run_limited() {
  local name="$1"; shift
  local rc
  set +e
  (
    ulimit -v 393216
    ulimit -c 0
    /usr/bin/time -f 'elapsed=%e RSS_KiB=%M exit=%x' -o "$result_dir/$name.time" \
      timeout --signal=TERM --kill-after=5s 120s "$@"
  ) > "$result_dir/$name.out" 2> "$result_dir/$name.err"
  rc=$?
  set -e
  printf '%s\n' "$rc" > "$result_dir/$name.exit"
  [[ "$rc" -eq 0 ]]
}
run_limited mixed_arithmetic prove -e 'perl -CS -Ilib' -v "$qa_dir/stage23_mixed_legacy.t" "$qa_dir/stage23_arithmetic.t"
grep -Fq 'Files=2, Tests=3705' "$result_dir/mixed_arithmetic.out"
grep -Fq 'Result: PASS' "$result_dir/mixed_arithmetic.out"
[[ ! -s "$result_dir/mixed_arithmetic.err" ]]
printf 'FORMAL_MIXED_ARITHMETIC=PASS\n' >> "$result_dir/summary.txt"

run_profile() {
  local name="$1" profile="$2" oracle_first="$3"
  local total expected mid rank
  if [[ "$oracle_first" == yes ]]; then
    run_limited "${name}_oracle_count" env STAGE23_ORACLE_PROFILE="$profile" perl "$qa_dir/stage23_forward_oracle.pl" count
    expected="$(tr -d '\r\n' < "$result_dir/${name}_oracle_count.out")"
  fi
  run_limited "${name}_formal_count" perl -Ilib "$qa_dir/stage23_candidate_probe.pl" count "$profile"
  total="$(tr -d '\r\n' < "$result_dir/${name}_formal_count.out")"
  [[ "$total" =~ ^[1-9][0-9]*$ ]]
  if [[ "$oracle_first" == yes ]]; then [[ "$total" == "$expected" ]]; fi
  mid="$(perl -MMath::BigInt -e 'my $n=Math::BigInt->new(shift); $n->badd(1)->bdiv(2); print $n->bstr' "$total")"
  run_limited "${name}_formal_unrank" perl -Ilib "$qa_dir/stage23_candidate_probe.pl" unrank "$profile" "$mid"
  run_limited "${name}_oracle_lex" env STAGE23_ORACLE_PROFILE="$profile" perl "$qa_dir/stage23_forward_oracle.pl" lex "$result_dir/${name}_formal_unrank.out"
  [[ "$(sed -n '1p' "$result_dir/${name}_oracle_lex.out")" == "$total" ]]
  [[ "$(sed -n 's/^lexical_ordinal=//p' "$result_dir/${name}_oracle_lex.out")" == "$mid" ]]
  run_limited "${name}_formal_rank" perl -Ilib "$qa_dir/stage23_candidate_probe.pl" rank "$profile" "$result_dir/${name}_formal_unrank.out"
  rank="$(tr -d '\r\n' < "$result_dir/${name}_formal_rank.out")"
  [[ "$rank" == "$mid" ]]
  for operation in count unrank rank; do
    [[ ! -s "$result_dir/${name}_formal_$operation.err" ]]
  done
  printf '%s total=%s middle_rank=%s PASS\n' "$name" "$total" "$mid" >> "$result_dir/profile_summary.txt"
}

run_profile mixed14x56 "3,3,3,3,3,3,3,3,3,3,3,3,3,17" yes
run_profile maxarena13x56 "3,4,4,4,5,5,5,5,5,5,4,4,3" no
printf 'FORMAL_SOURCE_NATIVE_REGRESSION=PASS\n' >> "$result_dir/summary.txt"
printf 'FORMAL_SOURCE_NATIVE_REGRESSION=PASS\n'
