# Etapa 55 — ensaio isolado dos cinco campos dos anos 1, 0 e −1

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE  
BASE_PRODUCAO=d9e5399bf33aa47c57c3fd57eb9e523169e01638  
BASE_QA=8ff71a4b0bb1dfc96ce5f8b8d55a5b106af71bd8  
ULTIMA_ETAPA_ACEITE=54  
ETAPA55=NOT_ACCEPTED

O percurso até −1 e a sua procedência são pré-requisitos. A [V4](STAGE55_CADEIA_RESULTADO_V4_20261213.md) demonstrou a numeração para o cálculo da fundação. A V5 investiga se a interface pública consegue construir e ler os anos distantes depois de cada escolha anual ter sido executada. A opção QA_ETAPA55_TRECHOS limita este candidato ao ensaio. A compilação habitual conserva todas as guardas anteriores. O ramo autorizado de produção permanece separado.

## Isolamento e decisão de cálculo

O fluxo recebe apenas o artefacto percurso-v4 da [execução 49106282877](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106282877) deste ramo, confere o SHA256 previamente fixado do manifesto, cada entrada e a revisão de origem. O acesso pela execução depende da retenção do ZIP. A prova isolada não constitui um serviço autónomo para cálculos arbitrários.

A via de consulta tem duas fontes de trabalho já realizado.

1. Os 721 lotes de intervalos gerados por CalcularLote, ficheiros p, são somados de novo desde a fundação, com identidade, ordem, limites e sobreposições validados. Os ficheiros r pertencem exclusivamente ao teste.
2. Para a agenda de perguntas da V4, recalcular MolhoProducaoPatch16 e AskBowlInSauceState em 40 processos com até 128 perguntas cada. Guardar apenas cálculo, pergunta, selo, primeiro valor e direção do fluxo. A memória usa o cálculo da fundação e as perguntas ordenadas. A procura binária localiza a pergunta exata pela data. Não escolhe o ano. A verificação das 5002 posições da campanha ocorre separadamente, antes de qualquer consulta.

CalendarDateSpaghetti recebe o dia de cálculo e o alvo. Não recebe o ano pretendido, uma família, um cursor ou o resultado do oráculo. Year5000 e PreviousYear constroem as famílias completas e escolhem de novo as posições com ChooseRankShort e a cardinalidade efetiva. A procura aplica a pertença inclusiva antiga por trechos de até 1024 transições, recua na igualdade da abertura e verifica (abertura, fecho]. O gestor confirma ano e extremos antes da cache. Na composição, uma vista privada de todos os portões anuais verificados traduz os índices locais para 0..G apenas para usar as duas rotinas de composição antigas. Preserva os dias, os comprimentos, os cortes interiores, o número do ano e os índices absolutos na assinatura e na leitura. A estrutura segue as fases e validações da etapa 54.

O código de compilação habitual das cinco unidades alteradas foi comparado estaticamente com o pai ao remover os blocos condicionais. A compilação de QA não é uma promoção para produção. Sem a opção de compilação da V5, a extensão fica desativada. Mesmo com a opção ativa, a campanha só cobre o cálculo da fundação e a direção retrospetiva dentro do orçamento. A execução pressupõe um diretório novo com integridade conferida pelo fluxo. Não usar como entrada livre de ficheiros.

## Critérios de prova

- Exigir as 5002 posições coincidentes. Na fundação, obter os mesmos 4244 dias e a mesma assinatura por extração com e sem a opção. Manter as guardas antigas. Exigir seis recusas, entre elas ausência de portão, cálculo e selo divergentes e a abertura de −1, que exigiria um ano adicional. Na falha não pode existir entrada anual na cache.
- Em cada ano, obter o fecho com a cache de estruturas vazia e repetir o primeiro dia, o interior e o fecho com a cache quente. Na igualdade do fecho, exigir a correção de abertura. Conferir os cinco campos e as cópias da assinatura. Cache fria refere-se à estrutura anual, pois os intervalos e fluxos estão disponíveis de antemão. São doze chamadas, com uma estrutura por processo.
- Em Pascal, recompor os portões pelo lado independente, validar as 40 fatias, as famílias e todas as fronteiras. Recalcular a âncora e os três últimos anos pelo seletor normativo. Inverter a partição, os nomes, os comprimentos e a posição da tecedura. Confrontar todas as leituras diárias e 52 controlos do anel por ano. Exigir ausência de linhas em falta ou excedentes, repetição idêntica e intercalação efetiva.
- FPC 3.2.2, -B -O2 -Cr -Co, 2 GiB e 120 s por compilação e processo de produção, 30 s por verificador. Até quatro preparadores de 384 MiB. Uma tentativa por revisão e 18 minutos por tarefa. Exigir recibos do código, calendário de origem, logs, códigos de saída, tempos, RSS, artefacto, CRC e manifesto. Em caso de falha preservar as provas e diagnosticar antes de repetir.
- Continuam de fora a integração geral sem o artefacto da campanha, a revisão de todas as reservas históricas, as demais entradas da auditoria e a decisão 8. Sem alteração do ramo de produção, fusão, main ou publicação.
