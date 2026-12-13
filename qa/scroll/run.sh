#!/usr/bin/env bash
# يختبر الملفات المركّبة نفسها ولا يضيف إلى مسار التحويل أي حساب بلغة أخرى.
set -euo pipefail
export LC_ALL=C.UTF-8
dir=$(realpath -- "${1:?يلزم مسار التجميع}")
exe=$(command -v -- "${2:?يلزم المفسر}")
exe=$(realpath -- "$exe")
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
key=$(tail -n 1 src/scroll/insertions.tsv | cut -f1)
(cd "$dir" && sha256sum --quiet -c -) <"qa/scroll/$key.sha256"
ulimit -c 0
ulimit -v 2097152
for testfile in test/scroll/*.false; do
  program=${testfile##*/}
  module=${program#*.}
  cat "$dir/$module" "$testfile" >"$tmp/$program"
  timeout 60s "$exe" -e "$tmp/$program" >"$tmp/out" 2>"$tmp/err" || {
    cat "$tmp/out" "$tmp/err" >&2
    exit 1
  }
  [[ ! -s "$tmp/err" ]] || { cat "$tmp/err" >&2; exit 1; }
  cmp "test/scroll/${program%.false}.expected" "$tmp/out"
  cat "$tmp/out"
  printf '\n'
done
# نرصد المسار داخل نسخة مؤقتة من الناتج، دون أن نضيف الطباعة إلى كتلة الإنتاج.
for observer in qa/scroll/traces/*.sed; do
  stem=$(basename "$observer" .sed)
  stem="qa/scroll/traces/$stem"
  sed -f "$observer" "$dir/arithmetic.false" >"$tmp/trace.false"
  cat "$stem.false" >>"$tmp/trace.false"
  timeout 60s "$exe" -e "$tmp/trace.false" >"$tmp/out" 2>"$tmp/err" || {
    cat "$tmp/out" "$tmp/err" >&2
    exit 1
  }
  [[ ! -s "$tmp/err" ]] || { cat "$tmp/err" >&2; exit 1; }
  cmp "$stem.expected" "$tmp/out"
  printf 'ثبت ترتيب العمليات في %s\n' "$stem"
done
# فحص الترتيب في وحدة المرجع المنفصلة، بما فيه الاستدعاءات التي تمر بجدول الحساب المشترك.
for observer in qa/scroll/reference/*.sed; do
  stem=$(basename "$observer" .sed)
  stem="qa/scroll/reference/$stem"
  sed -f "$observer" "$dir/reference.false" >"$tmp/reference.false"
  cat "$stem.false" >>"$tmp/reference.false"
  timeout 60s "$exe" -e "$tmp/reference.false" >"$tmp/out" 2>"$tmp/err" || {
    cat "$tmp/out" "$tmp/err" >&2
    exit 1
  }
  [[ ! -s "$tmp/err" ]] || { cat "$tmp/err" >&2; exit 1; }
  cmp "$stem.expected" "$tmp/out"
  printf 'ثبت ترتيب العمليات في %s\n' "$stem"
done
