# Etapa 55 — prova delimitada da cadeia anual V3

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE  
BASE_PRODUCAO=d9e5399bf33aa47c57c3fd57eb9e523169e01638  
BASE_QA=3603bd0c82a1412b3461d3d38cdac920364f0b11  
ULTIMA_ETAPA_ACEITE=54  
ETAPA55=NOT_ACCEPTED

A [V2](STAGE55_PREFIXOS_RESULTADO_V2_20261213.md) mediu 1,69–1,70 s por 32 intervalos de produção. A V3 amplia a experiência para verificar as [duas guardas históricas](STAGE55_GUARDAS_20261213.md) antes de dimensionar a campanha até −1. Decisões 11, 13, 14 e 16–18. Não se altera a produção, o catálogo, o oráculo existente, a regra do molho, a família de candidatos ou a numeração.

## Cadeia de confiança

Uma única tarefa em espaço novo compila o executável e produz os dois ficheiros de cada lote por comandos distintos. O ramo de produção chama CalcularLote da V1. A referência chama Sauce, AskBowl e ChooseRank de NormativeOracle para cada índice assinado. O fluxo regista comandos, limites, tempos, saídas, identidades e resumos, exige igualdade byte a byte e volta a conferir todos os resumos antes e depois do percurso. Só os resultados gerados pelos processos desta tarefa são admissíveis. Os ficheiros de pares coincidentes e os seus resumos, isoladamente, não autenticam a execução. Não se importam artefactos externos, portões absolutos, estado anual, anos estimados ou cursor. Reiniciar a tarefa exige refazer a verificação desde a fundação.

A identidade fixa projeto, versão, árvores src e test, fundação, cálculo, SHA, execução, tentativa 1, direção, índice inicial e dimensão. Cada lote de 64 linhas ocupa até 16 KiB. Um lote positivo e 148 negativos produzem 9536 linhas por via, 147 sobreposições, 64 índices positivos e 9325 negativos. Somar em ordem os 9389 intervalos distintos só após validar cada lote inteiro, incluindo a sobreposição. Recusar os onze desvios de sequência, origem, cálculo, forma, ordem, sobreposição, limite e desacordo do oráculo, comparando cada portão já conhecido com a sua cópia. O orçamento de 9325 é experimental. Se for insuficiente, a prova deve falhar antes de aceitar uma família incompleta.

## Critérios anteriores à execução

- Calcular a âncora e 1025 retrocessos individuais com o seletor e o cursor existentes. Sempre C=F=−15055671. Proibir chamada única com 1025 passos. No passo 480 exigir o ano 4520 com abertura −4088, dia −17092257. Repor temporariamente a janela antiga no novo fornecedor, exigir a falta do portão −4097 e a conservação integral do cursor. Voltar ao prefixo verificado, concluir a transição recusada e alcançar o ano 3975 sem salto. Total de duas recusas de percurso e sete de seleção, incluindo troca simultânea de posição e par escolhido.
- Guardar 1026 linhas de escolhas, além de cabeçalho e fecho. Cada linha contém passo, número, pergunta, selo, cardinalidade, posição, par escolhido e todos os pares ordenados. Um par contém índices de abertura e fecho e os dois dias absolutos. Exigir dias adjacentes, índice comum, numeração consecutiva, filtro de 252 a 5778 dias e pelo menos seis intervalos. O portão exterior à janela antiga serve para demonstrar completude. A âncora tem 43 alternativas.
- Em Pascal, reconstruir a âncora por distâncias residuais e as famílias seguintes por expansão do fecho. Cada auditor relê a cadeia desde a fundação. Nove fatias disjuntas de até 128 escolhas verificam também a posição pelo molho independente. A união deve cobrir os passos 0 a 1025 sem lacunas. As rotinas partilham BigInt, o oráculo não participa nas decisões de produção.
- FPC 3.2.2 com -B -O2 -Cr -Co. Até 2 GiB de espaço de endereços, 120 s por compilação ou execução de produção e 30 s por processo de referência. Até quatro trabalhadores de 448 MiB, ou um coordenador de 2 GiB. Limite da tarefa 18 minutos. Receber código zero e stderr vazio, conferir recibos, SHA, ZIP, CRC, manifestos, tempos e memórias. Preservar provas em caso de erro. Uma execução automática.
- Mesmo com sucesso restam 3976 transições até −1, a continuidade entre trechos anuais limitados por processo, a integração pública com cinco campos, as demais reservas da auditoria e a decisão 8. Não afirmar aceitação da etapa 55 nem alterar main, fundir ou publicar.
