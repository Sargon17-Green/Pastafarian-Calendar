# Etapa 48 — descoberta 24: escolha mensal local

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE
BASE_HEAD=1b68d8a9d00ee158bd1a11cb2fbf3f129905aecb
LAST_COMPLETED_STAGE=47
STAGE48_ACCEPTANCE=NOT_ACCEPTED

Fonte original recuperada na biblioteca do proprietário, 06-implementation-prompt.md, mapa linhas 998–1008, remendo24 linhas891–902, anexo A §19 linhas2808–2860, anexo B §8–9 linhas4004–4034 e §16 linhas4365–4403. Texto lido; identidade de bytes originais não reivindicada. A descoberta24 (etapa48) conserva a escolha local histórica `legacyChooseEachDaySeparately`; o remendo24 (etapa49) é outra etapa, não executada aqui.

Contrato da descoberta: K3..47, cada comprimento4..123, soma252..5778; resposta inicial inteira BigInt 1..2^127−1 e passo ±1. A escolha diária parte do resíduo de ringAnswer-1 módulo K, gira até mês com capacidade e decrementa. A legalidade exige multiplicidades exatas e primeira e última ocorrência em ordem estritamente crescente. Executar o ghost sem o corrigir. Não se implementa seleção por rank, DP de teceduras, comparação ghost/correct ou integração de molho. Os streams são testemunhas isoladas, não alegadas como saídas do molho.

Matriz fixa: onze vetores válidos, incluindo anos252,5778,3000, K3 e K47; para cada um seis primeiras respostas (1,2,K,2^64+1,M−1,M) e os dois sentidos. Modelo Python independente executado antes do commit: 132 casos,144300 dias,14 legais,4 só ordem inicial,21 só ordem final,93 sem ambas; logo 118 violações de legalidade na amostra. Estes números são previsão pré-Native, não resultado da implementação Pascal. Treze entradas inválidas; repetição determinística e entrada inalterada; oráculo direto recalcula cada posição por aritmética modular e verifica multiplicidades e primeira/última ocorrência. Sem generalizar frequência nem inventar erro histórico.

Implementação incremental exata do anel evita divisões BigInt a cada dia, sem mudar a escolha local. Memória O(L+K), no máximo 5778 posições de saída e 47 contadores; varrimento no máximo K candidatos por dia. FPC3.2.2 -Cr -Co, AS2GiB, compilação/execução120s, oráculo30s, tempo/RSS, regressões43–47, catálogo e artefacto com manifestos. Adjudicar provas antes da aceitação. Etapa49 não iniciada.

Nota de continuidade: o job paralelo etapa9 que falhou no apt HTTP403 foi repetido uma única vez; execução48977836433/job150644279907 conclusão SUCCESS, 230 células normativas MATCH, 224 seeded RED, 6 legacy MATCH, 0 inesperados segundo log; artefacto16618182978, 25714 bytes, digest de metadados c8cfb4afb37fa2df010ee36702a8ae78aa100d51a943c294b06716c0a9250679 (bytes ainda não recalculados nesta nota). A fonte etapa47 não foi alterada. Sem main, fusão ou publicação.
