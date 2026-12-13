#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
um_processo() {
  local alvo=$1 segundos=$2
  shift 2
  timeout --kill-after=5s "${segundos}s" /usr/bin/time -f '%e\t%M\t%x\t%C' -o "$alvo.tempo" \
    build/cadeia/sonda_cadeia "$@" > "$alvo.tsv" 2> "$alvo.log" || { cat "$alvo.log"; exit 1; }
  test ! -s "$alvo.log"
  test -s "$alvo.tsv"
  test "$(cut -f3 "$alvo.tempo")" = 0
  test "$(cut -f4 "$alvo.tempo")" = "build/cadeia/sonda_cadeia $*"
}

case "$1" in
  lote)
    ulimit -v 458752
    j=$2
    if (( j == 0 )); then d=1; n=1; else d=-1; n=$((1+63*(j-1))); fi
    base="evidence/lotes/$j"
    um_processo "$base.p" 120 produzir "$d" "$n"
    um_processo "$base.r" 30 referencia "$d" "$n"
    cmp "$base.p.tsv" "$base.r.tsv"
    test "$(wc -l < "$base.p.tsv")" = 65
    sha256sum "$base.p.tsv" "$base.r.tsv" > "$base.sha256"
    ;;
  fatia)
    ulimit -v 458752
    inicio=$2
    fim=$((inicio+127))
    if (( fim > 1025 )); then fim=1025; fi
    base="evidence/fatias/$inicio"
    um_processo "$base" 30 auditar "$inicio"
    total=$(tail -n1 evidence/anos.tsv | cut -f9)
    test "$(cat "$base.tsv")" = "$(printf 'FATIA_PASS\t%d\t%d\t%d\t%d' "$inicio" "$fim" "$((fim-inicio+1))" "$total")"
    ;;
  campanha)
    test ! -e evidence/lotes
    mkdir evidence/lotes evidence/fatias
    # Os ficheiros vêm exclusivamente dos processos filhos desta execução.
    # Não há transferência de lotes externos nem recuperação de uma cache.
    bash "$0" lote 0
    seq 1 148 | xargs -P 4 -n 1 bash "$0" lote
    for j in $(seq 0 148); do cat "evidence/lotes/$j.sha256"; done > evidence/fontes.sha256
    test "$(wc -l < evidence/fontes.sha256)" = 298
    sha256sum -c --quiet evidence/fontes.sha256
    um_processo evidence/anos 120 coordenar
    test "$(wc -l < evidence/anos.tsv)" = 1028
    test "$(tail -n1 evidence/anos.tsv | cut -f1-8)" = $'CADEIA_PASS\t149\t9389\t147\t11\t7\t2\t1025'
    sha256sum evidence/anos.tsv > evidence/escolhas.sha256
    seq 0 128 1025 | xargs -P 4 -n 1 bash "$0" fatia
    sha256sum -c --quiet evidence/fontes.sha256 evidence/escolhas.sha256
    for i in $(seq 0 128 1025); do cat "evidence/fatias/$i.tsv"; done > evidence/fatias.tsv
    test "$(awk '{s+=$4} END {print s}' evidence/fatias.tsv)" = 1026
    tail -n1 evidence/anos.tsv
    cat evidence/fatias.tsv
    echo 'COORDENADOR_V3_PASS' | tee evidence/resultado.txt
    ;;
  *) exit 2 ;;
esac
