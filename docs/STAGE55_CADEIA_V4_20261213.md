# Etapa 55 — campanha integral da numeração anual em QA

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE  
BASE_PRODUCAO=d9e5399bf33aa47c57c3fd57eb9e523169e01638  
BASE_QA=dab0d613488f54925767d67eee3ac5c261f7f0bd  
ULTIMA_ETAPA_ACEITE=54  
ETAPA55=NOT_ACCEPTED

Esta campanha testa a extensão autorizada na decisão 18. A [V3](STAGE55_CADEIA_RESULTADO_V3_20261213.md) mediu o custo e exercitou a continuidade além dos dois limites locais. Para alcançar 1, 0 e −1, cada trecho tem de se encadear com os anteriores. A V4 mantém as unidades de produção, as de teste, as decisões 14, 16 e 17 e as verificações da V3. No verificador independente foram ajustadas duas mensagens para evitar as cinco conversões implícitas apontadas pelo compilador da V3. Os acréscimos condicionais em dois ficheiros de QA só ativam o novo percurso quando se compila com QA_CADEIA_V4.

## Fontes e limites

Uma execução, tentativa 1. Os quatro grupos de intervalos usam a mesma revisão e árvores, o mesmo FPC 3.2.2 e as mesmas opções -B -O2 -Cr -Co. Os artefactos provêm obrigatoriamente da própria execução. O coordenador compara recibos e resumos, verifica a cobertura e só aceita grupos bem-sucedidos. Os comandos, saídas e tempos ficam nos grupos e os pares de ficheiros reaparecem no artefacto final. Não há cursor guardado, dados do utilizador ou artefactos de outra execução como entrada. O prefixo de V3 é necessariamente refeito para garantir essa proveniência numa campanha contínua.

- Orçamento de 18 minutos por tarefa. Até quatro grupos simultâneos com teto de 512 MiB por processo de compilação e quatro trabalhadores de 96 MiB por grupo. Concluídos os quatro grupos, uma tarefa anual separada com até 2 GiB e quatro verificadores de 384 MiB no máximo. Limites individuais de 120 segundos para compilar ou executar a produção e 30 segundos para cada oráculo. Interrupção sem aceitar resultado parcial se faltar cobertura, tempo ou memória.
- 721 lotes de 64 intervalos em cada via, um positivo e 720 negativos, repartidos pelo resto da divisão do ordinal por quatro. Da fundação até +64 e −45361, 45425 índices distintos e 719 sobreposições. Os 46144 valores de cada via incluem as sobreposições. O novo orçamento é uma previsão experimental. A inexistência da sentinela deve falhar a prova.
- Em cada processo os prefixos são reconstituídos em ordem a partir da origem, comparando produção e oráculo. Os onze controlos adversos de lote correm na primeira parte anual. Cada escolha guarda os índices e dias de todos os pares, o ano, o par escolhido, a pergunta, o selo, a cardinalidade e a posição. Exigir o conjunto completo e ordenado, o limite 252–5778 e o primeiro portão exterior à janela histórica nos retrocessos.

## Continuidade entre processos

O primeiro processo calcula Year5000 para C=F=−15055671 e aplica PreviousYear em sequência. Cada trecho seguinte volta a calcular Year5000 e reconstitui **todos** os passos prévios pela prova de escolhas da mesma tarefa. Para cada um, a família independente é reconstituída, conferida e as fronteiras são obtidas de novo dos portões verificados. Com fecho fixo e intervalos positivos entre 42 e 963, a sexta abertura está sempre dentro de 252–5778. Da sexta em diante a duração cresce estritamente. A reaplicação percorre as aberturas uma a uma até à posição já verificada. Compara o par reconstituído com a escolha registada e não copia para a transição seguinte uma estrutura anual lida do disco. A última escolha anterior é novamente executada por PreviousYear sobre o penúltimo ano e comparada integralmente antes de acrescentar um novo ano. O oráculo serve apenas para testar as escolhas da produção.

O fluxo só confirma um trecho depois de verificar a integridade dos seus ficheiros antes e depois da auditoria e de conferir pelo oráculo independente todas as posições novas. Os ficheiros isolados não constituem uma autorização para retomar. A prova depende do fluxo completo, incluindo a ordem, o êxito e os registos dos processos. O comando de conclusão isolado não certifica as posições.

| Trecho | Passos novos | Escolhas | Fatias de verificação |
|---|---|---:|---:|
| 0 | 0–895 | 896 | 7 |
| 1 | 896–1791 | 896 | 7 |
| 2 | 1792–2687 | 896 | 7 |
| 3 | 2688–3583 | 896 | 7 |
| 4 | 3584–4479 | 896 | 7 |
| 5 | 4480–5001 | 522 | 5 |

Exigir 5002 escolhas incluindo a âncora, cinco fronteiras repetidas, 40 fatias de até 128 posições, zero falhas inesperadas e os anos 1, 0 e −1 exatamente nos passos 4999, 5000 e 5001. Comparar as primeiras 1026 escolhas integrais com a V3 depois da execução. Conferir as tarefas, logs, recibos, limites, manifestos, CRC e resumos dos cinco ZIP. A prova de numeração não demonstra ainda as consultas públicas de cinco campos nem encerra os casos 45–47. Permanecem a integração e as outras reservas da auditoria. Sem decisão 8, fusão, main ou publicação.
