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
