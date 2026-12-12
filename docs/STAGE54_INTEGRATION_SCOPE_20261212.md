# Etapa 54 — integração do calendário e do molho

Base aceite `7ba228f713a836c3ccc60e9e48cb4a740a5dfe14`. O novo módulo de entrada é `src/Stage54Calendar.pas`. Decisões 11 e 13. Última etapa aceite 53.

O calendário usa também os módulos novos Stage54Sauce e Stage54YearBuilder. O objetivo descrito em 06-implementation-prompt.md, secção 13 e anexo B secção 18, é uma única via pública CalendarDateSpaghetti para o resultado de cinco campos. A consulta do ano executa o remendo 26 e preserva o percurso antigo. A estrutura usa o molho histórico relativo ao alvo como diagnóstico. SauceWithScars calcula a versão autoritativa com o primeiro dia do ano, cópias profundas, parcelas por referências, ordem retida, confirmação por ronda e 12 mexidas. Antes de aceitar o molho, comparar com o remendo 20. A prova desse remendo está em docs/STAGE41_ACCEPTANCE_20261209.md, apesar da indicação mais antiga de espera no registo de etapas.

A construção separa os estados 40, 50 e 60 dentro do construtor chamado no despacho 40. Validar o corte interior obrigatório, nomes distintos, dupla consulta à lista virtual, ordem e multiplicidades. Confirmar a estrutura imutável apenas após validação. A chave continua a ser o número do ano, com guardas de cálculo, abertura e fecho. O palpite mensal histórico não escolhe o dia. A consulta devolve ano, nome de costeleta, dia na costeleta, nome do mês e dia no mês. Os índices usados no TSV são validados contra os nomes reais no catálogo. Nenhuma chamada de produção a um oráculo.

Matriz de nove pares em torno de FOUNDATION, incluindo igualdade, vizinhos, abertura, fecho, dia seguinte, repetição e mudança do cálculo mantendo o número do ano. Previsão de quatro acertos de cache e cinco construções. Conferir 45 campos, palpite, via pública, repetição, chaves e estado do molho. O oráculo recalcula os portões, escolhas, estruturas e dias. Reutiliza no teste o ensaio Python de inserção da etapa 49, com rank inverso, sem carregar saídas Pascal como referência. SHA256 previsto para o TSV da62f82817c84c860b13db6357e1462e226a10c7dfe7da8c30095e2e0540cecc. O ensaio negativo alterou 56 para 57 e foi recusado.

Mantêm-se as guardas ±4096 e 1024 passos do ramo. Esta integração não basta para provar suporte a todos os anos nem substitui a auditoria da etapa 55.

Regressões 43–53 e catálogo preservados. FPC 3.2.2 -Cr -Co, 2 GiB de espaço de endereços, 120 s para compilar, 120 s para a sonda e 30 s para cada oráculo. Adjudicar a execução automática pelo SHA, tarefa, registo, recibos, ZIP, CRC, manifestos e resultados. Sem alegação de equivalência integral, fusão, alteração de main ou publicação.

## Complemento de compatibilidade antes da aceitação

O primeiro candidato 613753b7ce97ede9abd46174abdba02886076a37 passou a matriz de nove consultas e 45 campos em 42,23 s e 189404 KiB. Execução 48990284476, tarefa 150682996215, onze fluxos com sucesso. ZIP 16622839777 de 966326 bytes, SHA256 396e86c4968a282ee1317c2b6e4b63af1f588de89dc07a84e09ecec5fd801dd7 recalculado, CRC 88/88, 12 manifestos e 76 entradas. TSV igual à previsão.

A revisão manual das secções 1–4, 8 e 12 do anexo B identificou caminhos historicamente exigidos que as funções antigas do ramo já calculavam em forma simplificada. Para integrar o percurso físico, acrescentar Stage54LegacySauce, incluindo o cálculo sequencial das pedras numa cópia descartável, a tabela de moagem com sentinela, o histórico inverso e as contagens antigas corrigidas. Registar o vizinho fixo, a pergunta antiga dos portões e o salto por 365 como dados sem autoridade sobre a resposta. Não alterar os módulos aceites. Exigir que a estimativa 5005 continue a dar 5000 na âncora e que o salto negativo use o piso. Mesmo oráculo, mesmo TSV exigido e nova execução apenas no SHA alterado.
