#!/usr/bin/env bash
# تركيب إضافي فقط. لا يعرف هذا الملف أياً من قواعد التقويم.
# نحصر الأسطر القديمة بين جزأي الرقعة من دون حذف أو استبدال أو إعادة ترتيب.
set -euo pipefail
export LC_ALL=C
dest=$(realpath -m -- "${1:?يلزم مجلد للناتج}")
cd "$(dirname "$0")/../.."
sha256sum --quiet -c qa/scroll/originals.sha256
mkdir -p -- "$dest"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
map=src/scroll/insertions.tsv
awk -F '\t' 'NF!=4 || $1!=sprintf("%03d", NR) || $2!~/^(arithmetic|production|reference)$/ || $3!~/^[1-9][0-9]*$/ || $4!~/^[1-9][0-9]*$/ || $4+0<$3+0 {exit 1} END {if(!NR)exit 1}' "$map"
compose() {
  local lane=$1 raw=$2 out="$tmp/$1.body" n target first last cursor=1 length
  length=$(wc -l < "$raw")
  : >"$out"
  : >"$tmp/$lane.replayed"
  copy_original() {
    if (( $1 <= $2 )); then
      sed -n "${1},${2}p" "$raw" | tee -a "$tmp/$lane.replayed" >>"$out"
    fi
  }
  while IFS=$'\t' read -r n target first last; do
    [[ $target == "$lane" ]] || continue
    (( first >= cursor && last <= length ))
    copy_original "$cursor" "$((first-1))"
    cat "src/scroll/$n.open.false" >>"$out"
    copy_original "$first" "$last"
    cat "src/scroll/$n.close.false" >>"$out"
    cursor=$((last+1))
  done < <(sort -t$'\t' -k3,3n "$map")
  copy_original "$cursor" "$length"
  cmp "$raw" "$tmp/$lane.replayed"
}
# للرقعة الواحدة مواضع متلازمة. تحمل الإضافات رقم الرقعة نفسه ثم حرفاً.
# نفحصها معاً قبل فتح أي ملف ونرفض التداخل عند التركيب.
if [[ -s src/scroll/more.tsv ]]; then
  awk -F '\t' 'NR==FNR {lane[$1]=$2; next}
    NF!=4 || $1!~/^[0-9][0-9][0-9][a-z]$/ || seen[$1]++ || lane[substr($1,1,3)]!=$2 || $3!~/^[1-9][0-9]*$/ || $4!~/^[1-9][0-9]*$/ || $4+0<$3+0 {exit 1}' "$map" src/scroll/more.tsv
  cat "$map" src/scroll/more.tsv >"$tmp/joined.tsv"
  map="$tmp/joined.tsv"
fi
compose arithmetic src/bigint.false
compose production src/monster_bootstrap.false
compose reference test/normative_reference.false
cp "$tmp/arithmetic.body" "$tmp/arithmetic.false"
cat "$tmp/arithmetic.body" "$tmp/production.body" >"$tmp/production.false"
cat "$tmp/arithmetic.body" "$tmp/reference.body" >"$tmp/reference.false"
map=src/scroll/insertions.tsv
key=$(tail -n 1 "$map" | cut -f1)
(cd "$tmp" && sha256sum arithmetic.false production.false reference.false) >"$tmp/assembled.sha256"
cmp "$tmp/assembled.sha256" "qa/scroll/$key.sha256"
for file in arithmetic.false production.false reference.false assembled.sha256; do
  install -m 644 "$tmp/$file" "$dest/$file"
done
printf 'اكتمل تركيب الرقع حتى %s\n' "$key"
