#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
ulimit -v 524288
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test "$(git rev-parse HEAD^)" = 'dab0d613488f54925767d67eee3ac5c261f7f0bd'
test "$(git rev-parse HEAD:src)" = '3a24e82d194bbfa4b3a99104207f9ac92bbad74e'
test "$(git rev-parse HEAD:test)" = 'bb088bb404feb89edce6eb7a671abab887f406b2'
test "$(git rev-parse HEAD:CANONICAL_NAMES_LOCK.sha256)" = 'a9f38951b620b3dd0093cfc8b06697301ac00001'
test "$(git rev-parse HEAD:qa/etapa55/Stage55PortoesEmTrechos.pas)" = '8999ad8bb18fc405b95f56240b83f63acc32a930'
test "$(git rev-parse HEAD:qa/etapa55/Etapa55FamiliaIndependente.pas)" = 'b1989d5774055739557781e6e7b1fe266e8fb63f'
esperados="$(printf '%s\n' '.github/workflows/stage55-cadeia-integral-object-pascal-qa.yml' 'docs/STAGE55_CADEIA_V4_20261213.md' 'qa/etapa55/Etapa55Lotes.pas' 'qa/etapa55/sonda_cadeia.pas' 'qa/etapa55/cadeia_integral.inc' 'qa/etapa55/executar_integral.sh' 'qa/etapa55/preparar_integral.sh' 'qa/etapa55/Etapa55FamiliaIndependente.pas' | sort)"
test "$(git diff --name-only HEAD^ HEAD | sort)" = "$esperados"
test "$(git diff --diff-filter=M --name-only HEAD^ HEAD | sort)" = "$(printf '%s\n' qa/etapa55/Etapa55FamiliaIndependente.pas qa/etapa55/Etapa55Lotes.pas qa/etapa55/sonda_cadeia.pas)"
mkdir -p build/cadeia evidence
git rev-parse HEAD 'HEAD^{tree}' HEAD^ HEAD:src HEAD:test HEAD:qa/etapa55 > evidence/recibo.txt
printf '%s\n' "$GITHUB_RUN_ID" "$GITHUB_RUN_ATTEMPT" "$GITHUB_REF_NAME" >> evidence/recibo.txt
fpc -iV > evidence/compilador.txt
test "$(cat evidence/compilador.txt)" = 3.2.2
timeout --kill-after=5s 120s fpc -B -O2 -Cr -Co -dQA_CADEIA_V4 -Fu./src -Fu./test -Fu./qa/etapa55 -FU./build/cadeia -FE./build/cadeia qa/etapa55/sonda_cadeia.pas > evidence/compilacao.log 2>&1 || { cat evidence/compilacao.log; exit 1; }
sha256sum build/cadeia/sonda_cadeia > evidence/binario.txt
