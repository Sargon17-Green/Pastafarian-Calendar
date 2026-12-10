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
  printf 'NATIVE_SCOPE=正式來源舊域回歸\n'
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

check_blob "4a7cd53e7132a6b3ab5fdaffd2d93a498e9296a6" "lib/Pastafari/Monster/WeavingPrimitive.pm"
check_blob "bf77b36ccd2cb07d72527228ba951826abbbc8d1" "lib/Pastafari/Monster/MonthOccurrence.pm"
check_blob "8141c1fd0ef757daa857c70ecc048456f5fa5eb2" "t/97_stage23_formal_compatibility.t"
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
  printf 'FORMAL_SOURCE_NATIVE_REGRESSION=PASS\n' >> "$result_dir/summary.txt"
  printf 'FORMAL_SOURCE_NATIVE_REGRESSION=PASS\n'
else
  printf 'FORMAL_SOURCE_NATIVE_REGRESSION=FAIL\n' >> "$result_dir/summary.txt"
  if [[ "$test_rc" -eq 0 ]]; then
    test_rc=1
  fi
  exit "$test_rc"
fi
