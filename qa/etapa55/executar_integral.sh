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
    ulimit -v 98304
    j=$2
    if (( j == 0 )); then d=1; n=1; else d=-1; n=$((1+63*(j-1))); fi
    base="evidence/lotes/$j"
    um_processo "$base.p" 120 produzir "$d" "$n"
    um_processo "$base.r" 30 referencia "$d" "$n"
    cmp "$base.p.tsv" "$base.r.tsv"
    test "$(wc -l < "$base.p.tsv")" = 65
    sha256sum "$base.p.tsv" "$base.r.tsv" > "$base.sha256"
    ;;
  bloco)
    g=$2
    test ! -e evidence/lotes
    mkdir -p evidence/lotes
    seq "$g" 4 720 | xargs -P 4 -n 1 bash "$0" lote
    for i in $(seq "$g" 4 720); do cat "evidence/lotes/$i.sha256"; done > "evidence/fontes-$g.sha256"
    sha256sum --quiet -c "evidence/fontes-$g.sha256"
    echo "BLOCO_PASS $g"
    ;;
  fatia)
    ulimit -v 393216
    j=$2
    inicio=$3
    fim=$((inicio+127))
    if (( fim > 5001 )); then fim=5001; fi
    base="evidence/fatias/$inicio"
    um_processo "$base" 30 fatia "$j" "$inicio"
    total=$(tail -n1 "evidence/trechos/$j.tsv" | cut -f3)
    test "$(cat "$base.tsv")" = "$(printf 'FATIA_PASS\t%d\t%d\t%d\t%d\t%d' "$j" "$inicio" "$fim" "$((fim-inicio+1))" "$total")"
    ;;
  caminho)
    mkdir evidence/lotes evidence/trechos evidence/fatias
    for g in 0 1 2 3; do
      pasta="entrada/intervalos-v4-$g"
      (cd "$pasta" && sha256sum --quiet -c manifest.sha256)
      cmp "$pasta/recibo.txt" evidence/recibo.txt
      cmp "$pasta/compilador.txt" evidence/compilador.txt
      cmp "$pasta/binario.txt" evidence/binario.txt
      test "$(cat "$pasta/bloco.txt")" = "BLOCO_PASS $g"
      for i in $(seq "$g" 4 720); do
        for via in p r; do
          ln "$pasta/lotes/$i.$via.tsv" "evidence/lotes/$i.$via.tsv"
        done
        cmp "evidence/lotes/$i.p.tsv" "evidence/lotes/$i.r.tsv"
      done
      cat "$pasta/fontes-$g.sha256" >> evidence/fontes.sha256
    done
    test "$(wc -l < evidence/fontes.sha256)" = 1442
    sha256sum --quiet -c evidence/fontes.sha256
    for j in 0 1 2 3 4 5; do
      inicio=$((j*896))
      fim=$((inicio+895))
      if (( fim > 5001 )); then fim=5001; fi
      base="evidence/trechos/$j"
      if (( j > 0 )); then sha256sum --quiet -c evidence/confirmados.sha256; fi
      um_processo "$base" 120 trecho "$j"
      test "$(wc -l < "$base.tsv")" = "$((fim-inicio+4))"
      sha256sum "$base.tsv" > "$base.sha256"
      seq "$inicio" 128 "$fim" | xargs -P 4 -n 1 bash "$0" fatia "$j"
      sha256sum --quiet -c "$base.sha256" evidence/fontes.sha256
      for i in $(seq "$inicio" 128 "$fim"); do
        cat "evidence/fatias/$i.tsv" >> evidence/fatias.tsv
        sha256sum "evidence/fatias/$i.tsv" >> evidence/confirmados.sha256
      done
      cat "$base.sha256" >> evidence/confirmados.sha256
      sha256sum --quiet -c evidence/confirmados.sha256
      echo "TRECHO_PASS $j $inicio $fim"
    done
    test "$(wc -l < evidence/fatias.tsv)" = 40
    test "$(awk '{s+=$5} END {print s}' evidence/fatias.tsv)" = 5002
    um_processo evidence/final 120 concluir
    sha256sum --quiet -c evidence/confirmados.sha256 evidence/fontes.sha256
    test "$(wc -l < evidence/final.tsv)" = 7
    test "$(tail -n1 evidence/final.tsv | cut -f1,2,4,5)" = $'PERCURSO_INTEGRAL_PASS\t5001\t45361\t5'
    tail -n1 evidence/final.tsv
    echo 'CADEIA_V4_PASS' | tee evidence/resultado.txt
    ;;
  *) exit 2 ;;
esac
