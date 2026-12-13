#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
medir() {
  local nome=$1 limite=$2
  shift 2
  timeout --kill-after=5s "${limite}s" /usr/bin/time -f '%e\t%M\t%x\t%C' -o "evidence/$nome.tempo" \
    "$@" > "evidence/$nome.tsv" 2> "evidence/$nome.log" || { cat "evidence/$nome.log"; exit 1; }
  test -s "evidence/$nome.tsv"
  test ! -s "evidence/$nome.log"
  test "$(cut -f3 "evidence/$nome.tempo")" = 0
}
compilar() {
  local nome=$1
  shift
  mkdir -p "build/$nome"
  timeout --kill-after=5s 120s fpc -B -O2 -Cr -Co -Fu./src -Fu./qa/etapa55 -FU"./build/$nome" -FE"./build/$nome" "$@" "qa/etapa55/$nome.pas" > "evidence/compilar-$nome.log" 2>&1 || { cat "evidence/compilar-$nome.log"; exit 1; }
  sha256sum "build/$nome/$nome" >> evidence/binarios.txt
}
if [[ $1 == fluxo ]]; then
  ulimit -v 393216
  medir "perguntas/$2" 120 build/preparar_fluxos/preparar_fluxos "$2"
  exit 0
fi
test "$1" = campanha
mkdir -p evidence/perguntas producao/lotes
compilar preparar_fluxos
compilar rever_fluxos
compilar extrair_distante -dQA_ETAPA55_TRECHOS
compilar recusar_distante -dQA_ETAPA55_TRECHOS
compilar inverter_distante -dQA_ETAPA55_TRECHOS -Fu./test
if grep -iE 'NormativeOracle|NormativeCalendarOracle|Etapa55Inversao' evidence/compilar-{preparar_fluxos,extrair_distante,rever_fluxos,recusar_distante}.log; then exit 1; fi
for i in $(seq 0 720); do cp "entrada/lotes/$i.p.tsv" "producao/lotes/$i.p.tsv"; done
seq 0 128 5001 | xargs -P 4 -n 1 bash "$0" fluxo
for i in $(seq 0 128 5001); do cat "evidence/perguntas/$i.tsv"; done > producao/fluxos.tsv
test "$(wc -l < producao/fluxos.tsv)" = 5002
find producao -type f -print0 | sort -z | xargs -0 sha256sum > evidence/memoria.sha256
medir rever 30 build/rever_fluxos/rever_fluxos
grep -Fx $'FLUXOS_PASS\t5002' evidence/rever.tsv
# Uma estrutura local já conhecida, nos dois modos do mesmo SHA,
# comprova que o remendo não altera a via normal no ponto de origem.
for modo in habitual trechos; do
  opcoes=()
  if [[ $modo == trechos ]]; then opcoes+=(-dQA_ETAPA55_TRECHOS); fi
  mkdir -p "build/$modo"
  timeout --kill-after=5s 120s fpc -B -O2 -Cr -Co -Fu./src -Fu./test -Fu./qa/etapa55 -FU"./build/$modo" -FE"./build/$modo" "${opcoes[@]}" test/stage55_extrair.pas > "evidence/compilar-$modo.log" 2>&1 || { cat "evidence/compilar-$modo.log"; exit 1; }
  medir "$modo" 120 "build/$modo/stage55_extrair" 1
done
cmp evidence/habitual.tsv evidence/trechos.tsv
test "$(wc -l < evidence/habitual.tsv)" = 4246
# O processo de consulta só usa os intervalos da via de produção e os
# fluxos acabados de calcular. A referência fica reservada ao verificador.
for ano in 1 0 -1; do
  valores=$(awk -F '\t' -v a="$ano" '$1=="A" && $3==a {print $8,$9,$10,$11}' entrada/trechos/5.tsv)
  test "$(wc -w <<< "$valores")" = 4
  read -r ia ife abertura fecho <<< "$valores"
  if [[ $ano == -1 ]]; then
    medir recusas 120 build/recusar_distante/recusar_distante "$abertura"
    grep -Fx $'RECUSAS_PASS\t6\t0' evidence/recusas.tsv
  fi
  sha256sum -c --quiet evidence/memoria.sha256
  medir "extrair-$ano" 120 build/extrair_distante/extrair_distante "$ano" "$ia" "$ife" "$abertura" "$fecho"
  medir "inverter-$ano" 30 build/inverter_distante/inverter_distante "$ano" < "evidence/extrair-$ano.tsv"
  grep -Fx 'INVERSAO_DISTANTE_PASS' "evidence/inverter-$ano.tsv"
done
sha256sum --quiet -c evidence/memoria.sha256
(cd entrada && sha256sum --quiet -c manifest.sha256)
echo 'CONSULTAS_DISTANTES_PASS' | tee evidence/resultado.txt
