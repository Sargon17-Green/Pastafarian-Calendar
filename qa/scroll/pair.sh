#!/usr/bin/env bash
# فحص أثر طويل لزوج يوم الأصل. لكل مسار شاهد مستقل مؤرّخ، ولا يُستعمل شاهد أحدهما لإجازة الآخر.
set -euo pipefail
export LC_ALL=C.UTF-8
dir=$(realpath -- "$1")
exe=$(command -v -- "$2")
exe=$(realpath -- "$exe")
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
ulimit -c 0
ulimit -v 2097152
for lane in production reference; do
  cat "$dir/$lane.false" "qa/scroll/pair/$lane.false" >"$tmp/probe.false"
  timeout 590s "$exe" -e "$tmp/probe.false" >"$tmp/raw" 2>"$tmp/err" || {
    cat "$tmp/raw" "$tmp/err" >&2
    exit 1
  }
  [[ ! -s "$tmp/err" ]] || { cat "$tmp/err" >&2; exit 1; }
  sed 's/ *$//' "$tmp/raw" >"$tmp/$lane"
  # تحفظ كل رقعة لاحقة شاهد المرجع الخاص بها عند تغير القيم أو عمق المكدس.
  key=$(tail -n 1 src/scroll/insertions.tsv | cut -f1)
  if [[ -f "qa/scroll/pair/$key.$lane.expected" ]]; then
    cmp "qa/scroll/pair/$key.$lane.expected" "$tmp/$lane"
    continue
  fi
  cmp "qa/scroll/pair/$lane.expected" "$tmp/$lane"
done
awk 'NR==FNR {a[NR]=$0; next} FNR<=6 && a[FNR]!=$0 {n++} FNR==7 {eq=a[FNR]==$0}
 END {printf "عدد الأوعية المختلفة بين المسارين %d، تطابق الترتيب %s\n",n,eq?"نعم":"لا"}' "$tmp/production" "$tmp/reference"
