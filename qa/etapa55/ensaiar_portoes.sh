#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
# Apenas transporte de ficheiros, compilação, execução e medição.
sha256sum --check qa/etapa55/provas/arquivos.sha256
unzip -qq qa/etapa55/provas/percurso-v4.zip -d entrada
unzip -qq qa/etapa55/provas/consultas-v5.zip -d referencia
unzip -qq qa/etapa55/provas/perguntas-v6.zip -d campanha
(cd entrada && sha256sum --quiet -c manifest.sha256)
(cd referencia && sha256sum --quiet -c manifest.sha256)
(cd campanha && sha256sum --quiet -c manifest.sha256)
unzip -qq qa/etapa55/provas/percurso-v4.zip 'lotes/*.p.tsv' -d producao
sha256sum --quiet -c campanha/intervalos.sha256
compilar() {
  local nome=$1
  shift
  mkdir -p "build/$nome"
  timeout --kill-after=5s 120s fpc -B -O2 -Cr -Co -Fu./src -Fu./qa/etapa55 -FU"./build/$nome" -FE"./build/$nome" "$@" "qa/etapa55/$nome.pas" > "evidence/compilar-$nome.log" 2>&1 || { cat "evidence/compilar-$nome.log"; exit 1; }
  sha256sum "build/$nome/$nome" >> evidence/binarios.txt
}
medir() {
  local nome=$1 limite=$2 programa=$3
  shift 3
  timeout --kill-after=5s "${limite}s" /usr/bin/time -f '%e\t%M\t%x\t%C' -o "evidence/$nome.tempo" \
    "build/$programa/$programa" "$@" > "evidence/$nome.tsv" 2> "evidence/$nome.log" || { cat "evidence/$nome.log"; exit 1; }
  test -s "evidence/$nome.tsv"
  test ! -s "evidence/$nome.log"
  tail -n1 "evidence/$nome.tsv"
}
compilar auditar_prefixos
compilar validar_agenda
compilar descobrir_perguntas -dQA_ETAPA55_TRECHOS -dQA_TESTAR_PREFIXOS
compilar conferir_portoes -dQA_ETAPA55_TRECHOS
medir prefixos 30 auditar_prefixos
sha256sum --quiet -c campanha/fluxos.sha256
medir agenda 30 validar_agenda
medir recusas 30 descobrir_perguntas
sha256sum --quiet -c referencia/memoria.sha256
medir ano-1 120 conferir_portoes 1
medir ano-0 120 conferir_portoes 0
medir ano-menos-1 120 conferir_portoes -1
sha256sum --quiet -c referencia/memoria.sha256
(cd campanha && sha256sum --quiet -c manifest.sha256)
