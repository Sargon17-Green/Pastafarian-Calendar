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
# Trabalhar numa pasta nova. O produtor apenas abre os lotes p e a
# entrada normal com o prefixo da mesma tarefa. O teste entra no fim.
mkdir producao
compilar descobrir_perguntas -dQA_ETAPA55_TRECHOS
compilar extrair_autonomo -dQA_ETAPA55_TRECHOS
compilar validar_agenda
compilar inverter_distante -dQA_ETAPA55_TRECHOS -Fu./test
if grep -iE 'NormativeOracle|NormativeCalendarOracle|Etapa55Inversao' evidence/compilar-{descobrir_perguntas,extrair_autonomo,validar_agenda}.log; then exit 1; fi
v4=qa/etapa55/provas/percurso-v4.zip
v5=qa/etapa55/provas/consultas-v5.zip
echo "8b75d693ef521f12b9e9fab081627080bae9cb19a4c91cb86b50fbd7974ce381  $v4" | sha256sum -c -
unzip -qq "$v4" 'lotes/*.p.tsv' -d producao
find producao/lotes -type f -print0 | sort -z | xargs -0 sha256sum > evidence/intervalos.sha256
echo 'd75ab103cbfcd5a64bb8bcb25fcb157ae5c6537c11c9e954dc8bf151088f27e1  evidence/intervalos.sha256' | sha256sum -c -
test "$(wc -l < evidence/intervalos.sha256)" = 721
test ! -e entrada
test ! -e referencia
: > anterior.tsv
sha256sum anterior.tsv > anterior.sha256
for inicio in $(seq 0 448 5001); do
  fim=$((inicio+448))
  if (( fim>5002 )); then fim=5002; fi
  sha256sum -c --quiet anterior.sha256
  sha256sum -c --quiet evidence/intervalos.sha256
  test "$(wc -l < anterior.tsv)" = "$inicio"
  medir "percurso-$inicio" 120 build/descobrir_perguntas/descobrir_perguntas "$inicio" < anterior.tsv
  atual="evidence/percurso-$inicio.tsv"
  test "$(wc -l < "$atual")" = "$fim"
  head -n "$inicio" "$atual" | cmp anterior.tsv -
  sha256sum "$atual" >> evidence/prefixos.sha256
  cp "$atual" anterior.tsv
  sha256sum anterior.tsv > anterior.sha256
  echo "Prefixo reconstruido $inicio $fim"
done
sha256sum --quiet -c evidence/prefixos.sha256
sha256sum --quiet -c anterior.sha256
cp anterior.tsv producao/fluxos.tsv
sha256sum producao/fluxos.tsv > evidence/fluxos.sha256
# Uma divergência nunca substitui o prefixo confirmado.
base=evidence/percurso-0.tsv
head -447 "$base" > incompleto
sed '2s/-15057703/-15057702/' "$base" > pergunta
sed '1s/\t10\t/\t12\t/' "$base" > selo
sed '1s/\t1$/\t0/' "$base" > sentido
cat "$base" "$base" > excesso
for tipo in incompleto pergunta selo sentido excesso; do
  estado=0
  timeout --kill-after=5s 30s build/descobrir_perguntas/descobrir_perguntas 448 < "$tipo" > parcial 2> falha || estado=$?
  test "$estado" = 3
  test "$(cat falha)" = 'Prefixo recusado.'
  printf '%s\t%s\t%s\n' "$tipo" "$estado" "$(wc -l < parcial)" >> evidence/recusas.tsv
  sha256sum --quiet -c evidence/fluxos.sha256
done
test "$(wc -l < evidence/recusas.tsv)" = 5
echo 'RECUSAS_PASS 5'
# Apenas a partir deste ponto abrir a agenda V4 e os fluxos de controlo V5.
echo "81885d80dfaba1f4ed8291bdbdc5cdb74d9ebe2926aa9e8ddd48cc25377fe9d8  $v5" | sha256sum -c -
unzip -qq "$v4" -d entrada
unzip -qq "$v5" -d referencia
(cd entrada && sha256sum -c --quiet manifest.sha256)
(cd referencia && sha256sum -c --quiet manifest.sha256)
medir validar 30 build/validar_agenda/validar_agenda
grep -Fx $'AGENDA_PASS\t5002\t30211\t5' evidence/validar.tsv
sha256sum -c --quiet referencia/memoria.sha256
for ano in 1 0 -1; do
  valores=$(awk -F '\t' -v a="$ano" '$1=="A" && $3==a {print $8,$9,$10,$11}' entrada/trechos/5.tsv)
  test "$(wc -w <<< "$valores")" = 4
  read -r ia ife abertura fecho <<< "$valores"
  medir "extrair-$ano" 120 build/extrair_autonomo/extrair_autonomo "$ano" "$ia" "$ife" "$abertura" "$fecho"
  cmp "referencia/extrair-$ano.tsv" "evidence/extrair-$ano.tsv"
  medir "inverter-$ano" 30 build/inverter_distante/inverter_distante "$ano" < "evidence/extrair-$ano.tsv"
  grep -Fx 'INVERSAO_DISTANTE_PASS' "evidence/inverter-$ano.tsv"
  cmp "referencia/inverter-$ano.tsv" "evidence/inverter-$ano.tsv"
done
sha256sum -c --quiet referencia/memoria.sha256
sha256sum -c --quiet evidence/prefixos.sha256
echo 'DESCOBERTA_SEM_AGENDA_PASS' | tee evidence/resultado.txt
