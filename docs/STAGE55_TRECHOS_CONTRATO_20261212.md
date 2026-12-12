# Etapa 55 — extensão autorizada por trechos, primeira sonda

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE
BASE=d9e5399bf33aa47c57c3fd57eb9e523169e01638
ULTIMA_ETAPA_ACEITE=54
ETAPA55=NOT_ACCEPTED
PRODUCAO=INALTERADA

## Decisão 18 do proprietário, 12 de dezembro de 2026

São permitidas as extensões necessárias à conclusão do ramo, desde que não contrariem a Rola dos Tempos e preservem os critérios de aceitação. Mantêm-se decisões 14, 16 e 17. A autorização não permite inventar anos, mudar resultados, saltar transições, reduzir famílias, enfraquecer provas, aumentar os 2 GiB ou publicar. A implementação é um remendo acumulado em torno das chamadas históricas.

## Primeira peça executável, isolada

A auditoria demonstrou que a janela absoluta ±4096 e a guarda de 1024 transições impedem os casos 45–47. Há também guardas de índice em Stage42CutletPartitionDiscovery e Stage43CutletPartitionPatch; o caminho público e a cache precisam de revisão. Não basta remover um número limite.

Para cada N≥1, o intervalo positivo pergunta (F,F+N) e o negativo (F,F−N), com F=−15055671, taça 1, selo 1 e 922 alternativas; distância=41+posição. Cada intervalo depende apenas do índice absoluto e das fontes, não do ponto em que se divide o lote. Um lote calcula no máximo 64 intervalos. O anexo usa a posição seguinte contígua, uma sombra local e a soma/subtração cumulativa desde a fundação, sem substituição de índices. O cursor mantém a data de cálculo e as funções de seleção originais, chama uma transição de cada vez e exige fronteiras adjacentes, numeração ±1 e limites normativos. No máximo 1024 transições por chamada. A sonda limita os índices acumulados a ±4096; testa separadamente intervalos acima desse limite, sem fingir que já reconstruiu o portão absoluto. Não importa estado externo, não muda Stage33, Stage52, Stage53, Stage54 nem o oráculo.

Prova proposta: 32 intervalos em ambos os sentidos, incluindo 4093..4100, comparação com o oráculo Pascal independente e partição 3+5, cinco recusas; oito seleções completas (duas âncoras e seis transições), famílias ordenadas, posições, datas, 98 portões acumulados, duas divisões de lote e quatro recusas. FPC 3.2.2, -O2 -Cr -Co, 2 GiB e 120 s por processo. Nenhum resultado Native é afirmado antes da execução.

## Trabalho restante

1. Validar esta primeira peça, tempo e memória. 
2. Preparar receção de lotes e cadeia de prefixos verificáveis, com identidade de fontes, direção, continuidade, fronteiras sobrepostas e rejeição de falta/duplicação/alteração. Não confiar num estado de cursor fornecido externamente; comprovar a cadeia a partir da âncora 5000 e a família integral em cada transição.
3. Executar lotes limitados separados até aos anos 1, 0 e −1 (5001 transições atrás). Preservar os limites de cada execução e medir o custo efetivo. Não reenviar trabalho aceite sem necessidade.
4. Só depois integrar os remendos históricos de procura/portões/partição no caminho público, mantendo a validação (abertura,fecho], provas de cinco campos, regressões e demais reservas da auditoria Stage55. Não declarar a etapa aceite, nem aplicar decisão 8 antes de todos os requisitos.

Este é o início da extensão, não a conclusão da etapa 55 nem uma prova de conversão pública nos três anos extremos.
