#!/usr/bin/env bash
# يعيد تركيب فحوص الأثر المسجلة. النجاح هنا يعني مطابقة القياس المنشور بما فيه الإخفاق المعروف.
set -euo pipefail
export LC_ALL=C.UTF-8
dir=$(realpath -- "$1")
exe=$(command -v -- "$2")
exe=$(realpath -- "$exe")
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
key=$(tail -n 1 src/scroll/insertions.tsv | cut -f1)
(cd "$dir" && sha256sum --quiet -c -) <"qa/scroll/$key.sha256"
ulimit -c 0
ulimit -v 2097152
passed=0
failed=0
while IFS=$'\t' read -r name old exit_code match prior code before output rest; do
  case "$name" in
    small|shell)
      cat "$dir/reference.false" >"$tmp/program"
      if [[ "$name" == small ]]; then
        cat test/canonical/neutral.false >>"$tmp/program"
        sed -n '1,50p;71,147p' test/stage01_tests.false >>"$tmp/program"
      else
        cat src/canonical/bootstrap.false >>"$tmp/program"
        sed -n '1,16p;164,182p' test/stage01_tests.false >>"$tmp/program"
      fi
      cat test/canonical/drain.false >>"$tmp/program"
      ;;
    stage*)
      module=production
      if [[ "$name" == stage02* || "$name" == *reference* ]]; then module=reference; fi
      cat "$dir/$module.false" "test/$name.false" >"$tmp/program"
      ;;
    *) continue ;;
  esac
  [[ $(sha256sum "$tmp/program" | cut -d' ' -f1) == "$code" ]] || { echo "تغير برنامج $name" >&2; exit 1; }
  status=0
  timeout 60s "$exe" -e "$tmp/program" >"$tmp/out" 2>"$tmp/err" || status=$?
  if [[ "$status" != "$exit_code" || $(sha256sum "$tmp/out" | cut -d' ' -f1) != "$output" ]]; then
    printf 'تغيّر الأثر في %s\n' "$name" >&2
    cat "$tmp/out" "$tmp/err" >&2
    exit 1
  fi
  if (( status == 0 )); then
    [[ ! -s "$tmp/err" ]] || { cat "$tmp/err" >&2; exit 1; }
    passed=$((passed+1))
  else
    printf 'إخفاق مسجل في %s برمز %s\n' "$name" "$status"
    failed=$((failed+1))
  fi
done <"evidence/scroll/$key.tsv"
(( passed + failed == 19 ))
printf 'تطابق قياس الأثر، عدد الناجح %d وعدد المخفق %d\n' "$passed" "$failed"
