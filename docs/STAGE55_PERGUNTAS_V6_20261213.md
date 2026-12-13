# Etapa 55 — descoberta das perguntas sem agenda anual

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE  
BASE_PRODUCAO=d9e5399bf33aa47c57c3fd57eb9e523169e01638  
BASE_QA=a33f0ba1cd3cbc3dd564556ff2b170f35cf2cb27  
ULTIMA_ETAPA_ACEITE=54  
ETAPA55=NOT_ACCEPTED

O [diferencial V5](STAGE55_CONSULTAS_RESULTADO_V5_20261213.md) recebeu a agenda da V4. A V6 deve descobri-la em Pascal, sem usar a cadeia anual, a numeração calculada, as posições, os fluxos da V5 ou os intervalos do oráculo. Código e testes da integração V5 preservados em src e test. Só QA, cálculo da fundação e sentido retrospetivo. Sem alteração da produção, fusão, main ou publicação.

## Protocolo antes da execução

1. Em pasta nova conferir a impressão digital da cópia exata do ZIP V4. Extrair apenas os 721 ficheiros de intervalos p. Conferir o manifesto fixado dos 721 ficheiros. São intervalos reais do produtor já certificados em V4. Não lançar outra campanha de 45425 intervalos.
2. Descobrir as perguntas a partir de Year5000 e PreviousYear. Cada um dos doze processos começa no ano 5000 e reconstrói o percurso completo até ao ponto em que vai acrescentar até 448 fluxos. Não ultrapassar 1024 transições por trecho. Só a entrada normal produzida no processo anterior da mesma tarefa fornece os fluxos já calculados. Cada pergunta anterior deve coincidir exatamente com a produzida pelo seletor e passa de novo pela seleção com a família completa. Exigir numeração, continuidade e limites. Para cada pergunta nova invocar MolhoProducaoPatch16 e AskBowlInSauceState e escolher na família efetiva. Não fornecer abertura, posição ou ano como estado inicial.
3. Exigir igualdade integral de cada prefixo na continuação e proteger cada ficheiro por SHA256 antes do uso seguinte. Uma divergência interrompe a campanha. Em cinco execuções separadas apresentar um prefixo truncado, uma pergunta alterada, um selo trocado, uma direção nula e um prefixo com excesso. Exigir recusa explícita, saída 3, memória confirmada intacta.
4. Só então extrair os dados anuais e os ficheiros da V5. Comparar os 5002 fluxos com os 40 blocos em Pascal, conferir a ordem, os cinco pontos de sobreposição e os 30211 candidatos da V4. Recalcular as posições com resto decimal e avanço na cauda. Conferir novamente os 722 resumos de memória.
5. Nos anos 1, 0 e −1 fazer uma consulta com cache anual vazia ao penúltimo dia, depois ler o segundo dia, o penúltimo e o fecho com a estrutura já construída. Exigir correção no fecho e igualdade dos cinco campos entre as leituras do penúltimo dia. Inverter as três estruturas em Pascal com os dois vetores inicializados explicitamente e conferir todas as linhas e as inversões byte a byte com a V5. Os ficheiros de leitura registam a estrutura e o número de chamadas. A escolha dos dias de teste fica no programa de extração.
6. Uma tentativa, 18 minutos por tarefa, 2 GiB, FPC 3.2.2 com -B -O2 -Cr -Co, até 120 s por compilação ou processo de calendário e 30 s por verificador ou recusa. Conferir SHA, tarefa, logs, recibo, tempos, RSS, CRC, manifesto e comparações antes de aceitar a prova. Em caso de falha conservar provas e diagnosticar.

O resultado não certifica a geração integral a frio de todos os intervalos no mesmo processo, outras datas de cálculo ou a integração sem a opção de QA. Permanecem as restantes exigências da auditoria, incluindo percursos históricos e língua. A decisão 8 continua reservada à aceitação integral.
