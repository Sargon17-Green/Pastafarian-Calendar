# Etapa 55 — prova pública em QA do ano de 5778 dias

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE  
BASE_PRODUCAO=d9e5399bf33aa47c57c3fd57eb9e523169e01638  
ULTIMA_ETAPA_ACEITE=54  
ETAPA55=NOT_ACCEPTED

O [contrato V9](STAGE55_EXTREMOS_V9_20261213.md) foi cumprido em 13 de dezembro de 2026. Código 0b0ea798b8848635b568cd3c0380f9c30d4dd31b, árvore 09b5ff389793de32d513ae5fb57d501f30c4e434, pai ec095062d1f293036971d60dd09ba4101c709d75. O recibo também confirma src cdee0672bb4d034846595398e22ac517446eece3, test d83c85301d95d526ed8569a4d0211c798d8786b9 e qa/etapa55 e478e71c21f6f54d7d064ce22633ae3dda49af67. Nenhuma alteração no ramo oficial.

[Native 49110785511, tarefa 151069813909](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49110785511/job/151069813909) e [catálogo 49110785431, tarefa 151069813461](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49110785431/job/151069813461) concluídos com sucesso, tentativa 1. Conferidos a revisão, as tarefas, os registos, o recibo e o [artefacto 16674434586](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49110785511/artifacts/16674434586). O catálogo não gera ZIP. [Cópia da prova](../qa/etapa55/provas/extremos-v9.zip) com 195255 bytes, SHA256 937843a9ad17c3c8a36a683083c1758a97cf83fe28bfc89eb376262212249466 recalculado e igual ao registo e aos metadados. CRC 25/25, manifesto 24/24 sem omissões, SHA256 3073092707fdb6a88b1ca3a673f0ca9b3be8897f3e039ac70c3f4ee058963e7b.

## Cobertura observada

| Ano | Dias | Intervalos | Costeletas | Meses | Comprimentos | Meses de 123 dias | Regressos descontínuos |
|---:|---:|---:|---:|---:|---|---:|---:|
| 472 | 5778 | 9 | 8 | 47 | 122 a 123 | 44 | 5602 |
| 1179 | 5357 | 18 | 6 | 44 | 114 a 123 | 19 | 5203 |
| 1116 | 5330 | 17 | 10 | 46 | 97 a 123 | 5 | 5184 |

O ano 472 cobre os dias −34381726 a −34375949 para o cálculo −15055671. São exatamente 44 × 123 + 3 × 122 = 5778 dias. Esta prova alcança o caso 22 pela interface pública da compilação de QA. O ano 1179 escolheu também o mínimo admissível de meses para a sua duração. A presença de 18 ou 17 intervalos não obrigou a 17 costeletas. A [V8](STAGE55_COBERTURA_RESULTADO_V8_20261213.md) confirmou que apenas estes dois anos escolhidos admitem 17 costeletas no percurso medido. Não existe tal testemunho neste percurso. Não se generaliza a conclusão a outras entradas.

Houve 12 consultas públicas, três com cache anual vazia e nove com cache quente, incluindo o fecho, primeiro dia e interior. Separadamente, as 16465 leituras diárias das três estruturas passaram pela inversão em Pascal. O verificador recompôs o percurso de referência e recalculou a seleção normativa da âncora, dos três últimos anos e do próprio ano consultado. Os controlos do anel passaram 52 vezes por perfil. Nenhum mês de quatro dias foi observado nestes três perfis.

| Ano | Extração em segundos | RSS em KiB | Inversão em segundos | RSS em KiB |
|---:|---:|---:|---:|---:|
| 472 | 11,26 | 211756 | 9,36 | 19108 |
| 1179 | 8,88 | 170452 | 7,40 | 16672 |
| 1116 | 9,17 | 177492 | 7,58 | 16444 |

FPC 3.2.2 -B -O2 -Cr -Co, sem ligação do oráculo à extração. Avisos nas unidades anteriores, seis na compilação da consulta e quinze na da referência. Os seis processos medidos terminaram com saída 0 e stderr vazio. Limites de 2 GiB, 120 s por compilação ou extração e 30 s por verificador cumpridos.

## Continuação e limites

- [V4](STAGE55_CADEIA_RESULTADO_V4_20261213.md) e [V6](STAGE55_PERGUNTAS_RESULTADO_V6_20261213.md) comprovaram as 5001 transições anuais desde 5000 sem saltos, com 5002 escolhas e 30211 candidatos. Na V6 não se recebeu uma agenda anual. A memória de intervalos foi preparada na V4.
- [V5](STAGE55_CONSULTAS_RESULTADO_V5_20261213.md) e [V7](STAGE55_PORTOES_RESULTADO_V7_20261213.md) cobriram os anos 1, 0 e −1 e os seus 25 portões interiores. Juntando a V9 há 30278 dias em seis estruturas distintas. As releituras dos mesmos dias na V6 não são novas datas.
- Fazer a triagem de comprimentos mensais em Object Pascal em trechos limitados. Para cada escolha real, usar o primeiro dia, o molho e as perguntas 30 e 31 do ramo, conservar a família completa e inverter a escolha. Interromper a triagem no primeiro mês de quatro dias comprovado, guardar o par de portões e verificar esse perfil pela função pública. Não usar uma duração sintética como prova de consulta. Para 252 dias ou 17 costeletas, documentar a cobertura auxiliar existente e investigar entradas fora do percurso já esgotado sem repetir a mesma campanha.
- A via de QA requer a opção de compilação e ficheiros da campanha para a fundação. A integração normal deve ter origem e integridade verificáveis sem exigir resultados do oráculo. Preservar o limite por processo e a via histórica. Não disponibilizar os ficheiros como fonte de cálculo não verificada.
- A [auditoria integral](STAGE55_AUDITORIA_20261212.md) permanece aberta. A secção 2 exige uso exclusivo de Pascal desde o início. Há séries históricas em shell e conferências suplementares em Python, incluindo nesta investigação. A verificação em Pascal não apaga esse facto. Foi solicitada uma decisão sobre a admissibilidade de uma revalidação integral em Pascal com declaração das exceções históricas. Não se presume autorização. Continuam ainda a revisão dos 26 percursos físicos, os controlos de apresentação e a língua do material herdado. Sem decisão 8, fusão, main ou publicação.
