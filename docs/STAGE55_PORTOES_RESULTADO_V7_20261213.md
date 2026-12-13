# Etapa 55 — verificação dos portões interiores em Pascal

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE  
BASE_PRODUCAO=d9e5399bf33aa47c57c3fd57eb9e523169e01638  
ULTIMA_ETAPA_ACEITE=54  
ETAPA55=NOT_ACCEPTED

Em 13 de dezembro de 2026 os critérios do [ensaio V7](STAGE55_PORTOES_V7_20261213.md) foram verificados em 40a4fb3f4d49e44637952b60af9b3d4079938db3, árvore de511aaca9cada238a7a840959558db2074a4b9e, pai 186ff39158c08cbc70bc815c96e429a9691289be. Não houve alteração em src, test nem no catálogo relativamente à [V6](STAGE55_PERGUNTAS_RESULTADO_V6_20261213.md). A árvore de qa/etapa55 é c687bd977fc429fd2f08e302fc4357f9fe161ea4.

[Native 49109988574, tarefa 151067272762](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49109988574/job/151067272762) e [catálogo 49109988522, tarefa 151067272077](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49109988522/job/151067272077) concluídos com sucesso na tentativa 1. Conferidos SHA, registos, recibo e [artefacto 16674442884](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49109988574/artifacts/16674442884). O catálogo não produz ZIP. [Cópia do ZIP](../qa/etapa55/provas/portoes-v7.zip), 7492 bytes. SHA256 recalculado 6e58e2cde20eaba99d7395923874d8a3e3d98327a1f3f78769b005102ae10f37 igual aos metadados e ao registo da tarefa. CRC 27/27, manifesto 26/26, SHA256 aaffa7d085d825eee16f855152f182c3b01ac25f8e282ac6091e717e2c048fd9.

## Ensaios

Foram conferidos os três ZIP de entrada, os manifestos, os doze prefixos, as cinco recusas registadas e os 40 blocos. A exportação por Pascal reproduziu os 5002 fluxos e passou o confronto com as 30211 candidaturas em cinco fronteiras entre trechos. O programa construiu sete entradas inválidas em Pascal. O consumidor recusou cada uma no passo previsto, após 447, 1, 0, 0, 448, 120 e 241 fluxos validados, sem modificar a fonte.

| Ano | Portões interiores | Chamadas | Cache anual vazia | Reutilizações | Segundos | RSS em KiB |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 9 | 27 | 1 | 26 | 16,34 | 111784 |
| 0 | 9 | 27 | 1 | 26 | 18,95 | 186132 |
| −1 | 7 | 21 | 1 | 20 | 11,66 | 93000 |

Para cada portão interior foram consultados o dia anterior, o próprio dia e o dia posterior por ResolverComDiagnostico. As 75 leituras dos cinco campos e dos dois índices coincidiram com as estruturas invertidas. Não ocorreu recuperação nem correção de abertura anual. Por exemplo, no ano −1 o portão −42488 cai em −36383729. O dia seguinte passa do dia 530 da costeleta 16 ao dia 1 da costeleta 2 e regressa ao mês 8 na ocorrência 113.

Os três verificadores usaram 1,07 s e 2580 KiB, 0,03 s e 2936 KiB, 0,31 s e 3556 KiB. Os seis processos medidos tiveram saída 0 e stderr vazio. FPC 3.2.2 com -B -O2 -Cr -Co, 2 GiB, 120 s e 30 s respeitados. Quatro compilações concluídas, com avisos nas unidades herdadas.

## Alcance

A campanha verificou as posições e os controlos descritos em Pascal. O cálculo está fixado na fundação, com portões e fluxos anteriormente preparados, num candidato de QA. A V7 não demonstra alcance geral na compilação habitual. A exclusividade de linguagem em todo o histórico não pode ser certificada por uma campanha posterior. A secção 2 do documento original exige essa exclusividade. A [auditoria](STAGE55_AUDITORIA_20261212.md) permanece aberta, incluindo as provas de limites reais, as condições históricas, a apresentação e a língua. Sem decisão 8, fusão, main ou publicação.
