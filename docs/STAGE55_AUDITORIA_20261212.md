# Etapa 55 — auditoria de equivalência e fiabilidade

**Estado em 12 de dezembro de 2026** — auditoria parcial. A última etapa aceite no seu âmbito é a 54. Não há declaração de conclusão global. A decisão 8 continua por aplicar. As restrições de segurança e o teto real de 5778 dias continuam em vigor.

## Resultado da primeira prova

Ver [contrato](STAGE55_AUDIT_SCOPE_20261212.md), [recibos e critérios da inversão](STAGE55_INVERSAO_20261212.md) e [execução 48991509027](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48991509027). O código de produção permaneceu no estado testado em 0af6850cd32bebc603b8f98f42ee8cc86acd0513. As sondas de recuperação foram compiladas isoladamente com QA_ETAPA54. A integração normal foi compilada sem esse símbolo.

Os três pares no diferencial Pascal cobriram 690 valores das pedras, 21 gotas ocultas, 168 estados de geração das ocultas, 414 leituras, 1518 moagens visíveis, 138 gotas visíveis, 174 ordens, 1044 valores das taças, 198 fluxos e 396 seleções. As contagens decorrem dos ciclos completos da sonda e do seu fim normal. A máquina do molho foi comparada pelo estado final e pela recuperação em todas as rondas. Os traços internos completos das rondas são os da unidade PastafariCalendar. Não há observação direta de cada estado interno de SauceWithScars.

## Cobertura da secção 14.1

| Casos | Evidência | Limite |
|---|---|---|
| 1–3 | Fundação, vizinhos e pares que a atravessam, etapas 54 e 55 | Consultas reais |
| 4–5 | SAVE nos cinco limites, ainda dois negativos, empréstimo e resto | Aritmética auxiliar |
| 6–10 | 720 ordens e 1440 consultas a partir da última taça, ambos os sentidos | Estados de controlo e fluxos reais |
| 11–17 | 16 seleções curtas e 16 largas, incluindo as transições em M e M² | A escolha é determinística e tem viés |
| 18–20 | Índices ±1 e ±2 e duas verificações de assimetria | Portões reais |
| 21–25 | 252, 5778 e três recusas de 5779 a 5781 | Durações sintéticas verificadas no filtro e na pertença, sem data integral nesses extremos |
| 26–30 | Abertura, primeiro dia, interior e fecho, incluindo cálculo no portão da fundação | Consultas reais das duas matrizes |
| 31–36 | Famílias extremas nas regressões de partição e dos meses | A amostragem de estruturas completas não garante todos os extremos na via pública |
| 37–41 | Intercalação, nomes distintos e ocorrências separadas. Regressões 49–51 de 47820 dias | A tecedura máxima de 5778 dias foi verificada como família |
| 42–44 | Anos 5000, 5001 e 4999 | Via pública |
| 45–47 | Anos 1, 0 e −1 | Inalcançáveis sob as guardas atuais |
| 48–50 | Cache fria e quente, repetição e substituição de cálculo para o mesmo ano | Inclui retorno ao cálculo anterior |
| 51–54 | 17 nomes de costeletas e 47 nomes de meses por índice. O catálogo congelado não ordena por texto | Não existe uma segunda apresentação comutável para uma comparação entre idiomas |
| 55 | Textos novos em português, catálogo canónico testado | Comentários e mensagens históricos em inglês ainda existem, por exemplo em PastafariCalendar e Stage39YearStructureCache |

## Inspeção dos 26 percursos físicos

Esta inspeção distingue execução observada, presença no código e equivalência aritmética. Não certifica 26 descobertas históricas originais. A reprodução de um defeito para um ensaio não demonstra que ele tenha ocorrido no passado.

| Remendo | Leitura do código de produção |
|---|---|
| 01 | RestoAntigo e GuardarComRemendo calculam o resto e substituem zero por M. |
| 02 | EtiquetaAntiga, incremento condicional e guarda redundante na fundação. |
| 03 | DistanciaAntiga é calculada e comparada com a diferença cronológica antes do incremento. |
| 04 | MutacaoAntiga opera numa cópia, depois as cinco posições são sobrescritas com leituras da imagem. |
| 05 | OcultasComRemendo guarda em 8−k e LerOculta adapta o limite inferior do vetor. |
| 06 | AnteriorAntigo permanece para o histórico visível. Os outros índices passam pela leitura oculta. |
| 07 | A tabela MoagemComSentinela mantém a linha zero e as onze linhas válidas. |
| 08 | PosicaoUm é convertida para o índice de base zero antes de Permutar. |
| 09 | PorPosicao referencia os identificadores da ordem da ronda nas parcelas. |
| 10 | A máquina lê Imagem e escreve Sombra, com confirmação única. Não se encontrou uma segunda rotina autónoma de contaminação das taças. |
| 11 | A ordem da gota 46 fica retida durante as 12 mexidas. Não há caminho separado de sobrescrita e posterior restauração. |
| 12 | VizinhoFixoAntigo permanece como diagnóstico nos selos estruturais. As consultas leem a ordem retida. O caminho dos portões não passa por esse diagnóstico. |
| 13 | ChooseRankShort testa o limite e aplica a redução só depois. A redução antiga está incorporada na expressão, sem função legada separada. A cauda é tratada por fórmula fechada. |
| 14 | ChooseRankWide usa os dígitos de base M uma vez. A rejeição desloca o número composto e a produção calcula o destino diretamente. |
| 15 | TSeletorComHistorico.Portao regista as duas perguntas. A implementação herdada recompõe a pergunta com sinal, sem consumir diretamente o registo. |
| 16 | CandidatoAnoLegacy admite o teto histórico. CandidatoAnoPatch16 aplica 5778 antes da ordenação. |
| 17 | Selecionar mantém ordenação estável por duração seguida de desempate local por abertura. O conjunto de 43 candidatos da fundação não testa um empate real. |
| 18 | EstimativaPorSaltoAntigo usa piso e não governa a seleção anual. |
| 19 | KeyOf mantém o número do ano. A consulta verifica cálculo, abertura e fecho sob exclusão mútua. A chave converte para Int64 e a cache não tem política de capacidade geral. |
| 20 | O cálculo relativo ao alvo é executado e ignorado. A entrada autoritativa é o primeiro dia do ano. |
| 21 | Família legada sem corte obrigatório e contagem de blocos filtrados quando o cálculo é um portão interior. |
| 22 | A seleção de nomes compara a sequência com repetição com a sequência distinta e mantém a ordem por índices. |
| 23 | O materializador limitado da etapa 46 permanece no ramo. O construtor usa TVirtualLegacyList e verifica duas leituras da mesma posição. |
| 24 | PorPosicao executa a proposta histórica e só a aproveita se coincidir integralmente com a tecedura selecionada. |
| 25 | OldContiguousMonthDayGuess permanece para diagnóstico. O dia deriva do número de ocorrências. |
| 26 | A procura antiga inclui as duas pontas. Na igualdade com a abertura, o remendo recua ao ano que aí fecha. |

Nos portões e nos selos de escolha do ano o seletor já aceite utiliza MolhoProducaoPatch16. A construção anual usa SauceWithScars. Os resultados comparados são compatíveis. Esta estrutura não basta para afirmar presença literal de todo o legado em todos os trajetos. A prova dos 26 percursos físicos continua aberta.

## Fiabilidade da secção 14.3

- A e B. Com e sem percurso e com contadores iniciais de 0 a 100 os cinco campos mantiveram-se. A entrada interna do arranque existe mesmo com o percurso desativado.
- C a F. Cache, validação duplicada, tentativas 0 a 3, esgotamento na quarta falha do calendário e esgotamento na segunda falha do molho. As exceções explícitas não forneceram respostas alternativas.
- G e H. Consultas intercaladas e repetidas, duas instâncias em tarefas concorrentes, assinaturas conservadas. Esta amostra não prova a ausência universal de corridas.
- I e J. Verificadas as duas ordens de inserção das estruturas e o conjunto de modos fixo. Não se encontrou um registo global configurável independente da cache para testar todas as permutações possíveis.
- K. A leitura das rotinas alcançadas não revelou seleção de datas por relógio, acaso, métricas ou identidade de alocação. A medição de recursos é externa.
- L a N. Erro na fase 40 antes de confirmar deixa a cache vazia. Na fase 80 conserva a entrada. As 58 reinvocações depois de esgotar o molho coincidem com a referência.
- O. As unidades do oráculo estão em test. O executável público não recebe respostas do verificador. As verificações externas ao código Pascal de etapas anteriores impedem atestar exclusividade de linguagem ao longo de todo o histórico.

## Decisão substantiva pendente

A passagem de 5000 para 1 exigiria pelo menos 29994 intervalos. A janela inteira comporta 8192 e a procura antiga permite 1024 transições, com no máximo mais uma correção na igualdade. Em particular, para o cálculo da fundação, o modelo independente reconstruiu o ano 4520 após 480 retrocessos. A abertura está no portão −4088, dia −17092257. Do portão −4096 até à abertura há 3557 dias. Mesmo somar o máximo de 963 ainda deixa o portão seguinte dentro do intervalo de candidatura. Truncar a lista altera a família. Esse cálculo foi realizado por QA e não prova uma execução pública em Pascal até ao ano 4520.

Decidir se se pode estender a produção por segmentos com recibos verificáveis, sem mudar a regra de transição, o limite de 2 GiB nem os tempos por execução. Cada segmento teria de confirmar a identidade do cálculo e das fontes, os portões de sobreposição, a adjacência anual, o conjunto integral de candidatos e a continuidade da posição escolhida. Rejeitar segmentos truncados ou de outro cálculo. Não usar o salto por 365, renumerar um ano sintético ou reduzir a matriz de aceitação. O trabalho é ainda parte da etapa 55. Também restam as reservas linguísticas, a cobertura integral dos percursos históricos e a verificação exclusiva em Pascal dos requisitos aplicáveis.

## Prova complementar em Object Pascal verificada

[Execução 48992246900](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48992246900), tarefa 150689252422, tentativa 1, sucesso. Código eb4104296dbd78550f21d9b81f6598e8dfbc6bb8, árvore 3c19e1de02c85ba61277681f546a2dbe393d78ea, pai 0c59afe4f992f3d71d278922309b2277a4fe3df9. Os recibos correspondem. Catálogo 48992246825 com sucesso. Os sete fluxos paralelos e principal consultados terminaram com sucesso nos metadados. Foi auditado o ZIP do fluxo específico da inversão. A comparação de 0af6850cd32bebc603b8f98f42ee8cc86acd0513 ao código desta prova confirmou três commits adicionais e nenhum caminho alterado em src.

[Artefacto 16624600391](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48992246900/artifacts/16624600391), 342501 bytes, SHA256 recalculado 83533545e7f4dd63680dd8b04fbe3dc138b5990cba309e30520d4951a0a76034, igual ao registo da tarefa e aos metadados. CRC e UTF-8 47/47, um manifesto completo de 46 entradas, SHA256 do manifesto 92e65474db6226a66fa0fd341d11df3fecfa392c51b727a8b9b504dbd0fe5b5f. FPC 3.2.2, -B -O2 -Cr -Co, seis avisos na compilação da extração e 17 na do verificador. As 14 execuções dos dois programas tiveram saída zero e stderr vazio. Com limite de 2 GiB, o maior RSS de extração foi 187744 KiB e o da inversão 15748 KiB. Os máximos de 23,65 s e 16,07 s respeitaram os limites de 120 s e 30 s.

| Perfil | Cálculo | Alvo | Ano | Dias | Costeletas | Meses | Retornos a um mês | Chamadas públicas |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | −15055671 | −15055671 | 5000 | 4244 | 6 | 45 | 4122 | 4 |
| 2 | −15055671 | −15057703 | 4999 | 4126 | 8 | 34 | 3976 | 3 |
| 3 | −15055671 | −15053458 | 5001 | 5567 | 8 | 46 | 5389 | 3 |
| 4 | −15055670 | −15055672 | 5000 | 5160 | 7 | 45 | 4998 | 4 |
| 5 | −15055672 | −15055670 | 5000 | 3569 | 6 | 43 | 3417 | 4 |
| 6 | −15055688 | −15061829 | 4999 | 2824 | 6 | 27 | 2690 | 4 |
| 7 | −15055668 | −15055671 | 5000 | 3195 | 6 | 33 | 3071 | 4 |

Os sete perfis passaram a prova inversa da posição da tecedura e dos comprimentos. São 28685 leituras de dias de estruturas confirmadas, 27663 retornos a meses interrompidos e 26 chamadas públicas, incluindo a chamada inicial de cada perfil. Os sete TSV diários têm 28699 linhas contando os sete cabeçalhos e sete fechos. Os totais e as posições integrais em decimal estão nos ficheiros prova-1.tsv a prova-7.tsv do ZIP. As 52 verificações do anel passaram, 45 por repetição e sete por distância algébrica, incluindo 14 inícios rejeitados. Este resultado não autoriza afirmar uniformidade estatística.

A nova prova é independente do código de seleção da tecedura, mas partilha o tipo BigInt do ramo e a identidade matemática de inserção. O verificador não importou dados de implementação de outro ramo. A aceitação final permanece pendente pelas razões acima.
