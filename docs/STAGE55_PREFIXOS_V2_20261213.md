# Etapa 55 — segunda sonda: prefixos recebidos entre processos

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE
BASE_PRODUCAO=d9e5399bf33aa47c57c3fd57eb9e523169e01638
BASE_QA=313169d0fe9be99509be876cad615070b13a7796
ULTIMA_ETAPA_ACEITE=54
ETAPA55=NOT_ACCEPTED

A decisão 18 permite esta extensão delimitada. O código de produção, o oráculo Pascal e a sonda V1 permanecem intactos. A V1 já foi adjudicada e não se repete. A V2 testa a receção efetiva de ficheiros produzidos por seis invocações distintas; não é uma campanha histórica integral.

## Protocolo verificável

O cabeçalho fixa o projeto, versão, árvores Git de src e test, fundação, direção, primeiro índice absoluto e tamanho. Cada linha fixa direção, índice e intervalo em decimal. A identidade das árvores é conferida no fluxo, não é uma assinatura nem prova por si só. O produtor chama CalcularLote da V1. O recetor aceita apenas o próximo lote esperado na direção indicada, com uma linha de sobreposição depois do primeiro lote. Não importa dias absolutos, ano, rank nem cursor. A origem de ambos os prefixos é a fundação; cada intervalo recebido é recalculado pelo oráculo Pascal independente. As linhas devem coincidir exatamente; a sobreposição também é verificada contra o dia previamente confirmado. A atualização usa sombra local e só confirma depois do lote integral.

A sonda possui três lotes de 32 intervalos por direção, índices 1..32, 32..63, 63..94. São 192 linhas de intervalos recebidas, 188 índices distintos e quatro sobreposições. Compara os 189 portões absolutos (incluindo zero) com o seletor original; compara ainda oito seleções completas, incluindo famílias ordenadas, duas âncoras e seis transições consecutivas. Onze recusas adversas: ordem inicial, direção inicial, repetição, fonte, direção no cabeçalho, falta, duplicação de linha, mutação do intervalo, troca de ordem, linha excedente, início sem sobreposição. Duas recusas de portão não confirmado. Depois de cada recusa de lote o comprimento, os contadores e os extremos devem permanecer iguais. A comparação de seleção não substitui o diferencial independente das etapas anteriores.

FPC 3.2.2, -B -O2 -Cr -Co; 2 GiB e 120 s por compilação ou execução, incluindo cada produtor e o recetor. Limite de 16 KiB por ficheiro e 94 índices por direção nesta sonda. Recibo de árvore e manifesto de evidência; nenhuma afirmação de Native antes do resultado.

## Continuação necessária

O recetor atual é um processo único, deliberadamente limitado a 94 índices por direção; não se pode estender apenas aumentando o limite. A próxima peça deverá manter um coordenador de confiança que consuma os resultados de verificações independentes e limitadas por lote, numa ordem contínua desde a fundação. Se reiniciado, não aceitar estado importado como prova: reconstruir a validação ou usar um mecanismo de proveniência efetivamente verificável. O SHA de um ficheiro só verifica integridade, não demonstra cálculo. Os recibos deverão vincular entradas, fontes e continuidade dos anos, com toda a família de candidatos e portões de sobreposição. Medir custos por lote antes de executar a campanha de 5001 retrocessos. Não retirar as guardas históricas, não saltar anos nem alterar resultados. Casos 45–47 e integração pública continuam não demonstrados; restantes reservas da etapa 55 continuam abertas. Não aplicar decisão 8, main, fusão ou publicação.
