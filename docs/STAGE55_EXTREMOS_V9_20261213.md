# Etapa 55 — estruturas dos anos 472, 1179 e 1116

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE  
BASE_PRODUCAO=d9e5399bf33aa47c57c3fd57eb9e523169e01638  
ULTIMA_ETAPA_ACEITE=54  
ETAPA55=NOT_ACCEPTED

A [V8](STAGE55_COBERTURA_RESULTADO_V8_20261213.md) identificou um ano escolhido de 5778 dias e dois anos escolhidos com pelo menos 17 intervalos, todos com cálculo na fundação. A V9 ensaia estas escolhas reais. As únicas alterações aos programas de QA são condicionais a QA_ETAPA55_EXTREMOS. Permanecem os testes anteriores. Nenhuma alteração a src, test ou ao catálogo.

| Ano | Índices de portão | Abertura excluída | Fecho incluído | Dias |
|---:|---|---:|---:|---:|
| 472 | −38500 a −38491 | −34381727 | −34375949 | 5778 |
| 1179 | −32496 a −32478 | −31372122 | −31366765 | 5357 |
| 1116 | −33057 a −33040 | −31637673 | −31632343 | 5330 |

Receber a memória de intervalos e fluxos validada na V6 e reconferida na V7. Verificar a integridade dos ZIP e das entradas. O cálculo público só recebe o dia de cálculo e o dia de consulta. Os índices e os extremos observados servem para conferir a resposta e localizar a estrutura após a primeira consulta. Exigir quatro chamadas por perfil, incluindo o fecho em cache anual vazia e quente, o primeiro dia e o interior. Validar os cinco campos, as assinaturas e todas as linhas. Em executável separado reconstituir a cadeia de referência e recalcular a escolha do próprio ano com o seletor normativo. Confirmar os cinco pontos de sobreposição, as famílias completas, as inversões de índices e as 52 verificações do anel por perfil.

No ano 472 são obrigatórios 47 meses. Com 46 meses de 123 dias só se chegaria a 5658 dias. A capacidade de 47 meses é de 5781 dias, sobrando exatamente três dias de capacidade. Logo cada mês tem entre 120 e 123 dias. O teto anual admissível mantém-se em 5778. Nos anos 1179 e 1116 a seleção de 17 costeletas é possível. Registar o valor realmente observado, sem o impor. Registar também os extremos e as frequências de comprimentos mensais. Ausência de testemunho não é prova de impossibilidade.

FPC 3.2.2 com -B -O2 -Cr -Co, 2 GiB, 120 s por compilação ou extração e 30 s por inversão. Uma tentativa, máximo de 18 minutos por tarefa. Exigir os recibos, registos, tempos, RSS, saídas, ZIP, CRC e manifesto. Em falha, preservar e diagnosticar antes de novo ensaio. A prova mantém o âmbito delimitado do ramo de QA. Sem decisão 8, fusão, main ou publicação.
