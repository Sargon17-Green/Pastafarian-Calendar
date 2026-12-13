# Etapa 55 — cinco campos dos anos 1, 0 e −1 em QA

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE  
BASE_PRODUCAO=d9e5399bf33aa47c57c3fd57eb9e523169e01638  
ULTIMA_ETAPA_ACEITE=54  
ETAPA55=NOT_ACCEPTED

Em 13 de dezembro de 2026 o [contrato V5](STAGE55_CONSULTAS_V5_20261213.md) passou para o cálculo da fundação. SHA 1a60ff445392bbe7f16c03bb5dd3cdaf3069362e, árvore fd8f2317482b62c524982c29b68cf9426065d5a4, pai 8ff71a4b0bb1dfc96ce5f8b8d55a5b106af71bd8. Os cinco ficheiros com alterações condicionais reproduzem o texto anterior sem QA_ETAPA55_TRECHOS. A compilação habitual não disponibiliza as consultas distantes.

[Native 49108238940, tarefa 151061751885](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49108238940/job/151061751885) e [catálogo 49108238839, tarefa 151061751660](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49108238839/job/151061751660) concluídos com sucesso na tentativa 1. Conferidos os registos de ambas as tarefas e o recibo de revisão, árvore, pai, execução e ramo. O catálogo não emite artefacto.

## Integridade das provas

- [Percurso V4](../qa/etapa55/provas/percurso-v4.zip) proveniente do [artefacto 16673821123](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106282877/artifacts/16673821123). 1152116 bytes, SHA256 8b75d693ef521f12b9e9fab081627080bae9cb19a4c91cb86b50fbd7974ce381, CRC 1599/1599 e 1598 entradas no manifesto. [Prova anterior](STAGE55_CADEIA_RESULTADO_V4_20261213.md).
- [Consultas V5](../qa/etapa55/provas/consultas-v5.zip) provenientes do [artefacto 16673524519](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49108238940/artifacts/16673524519). 427951 bytes, SHA256 81885d80dfaba1f4ed8291bdbdc5cdb74d9ebe2926aa9e8ddd48cc25377fe9d8, CRC e UTF-8 166/166. Manifesto SHA256 1aec56737989a98028361c67b0a19f4668071ec6aa054a99d28d626961448806, 165/165 entradas. As duas cópias de prova mantêm os bytes de origem em QA para além da retenção das execuções.
- Os dois SHA256 conferem com as tarefas e os metadados. Identidade entre os recibos da V4 e o manifesto fixado. As 722 entradas da memória correspondem aos 721 lotes de produção e à concatenação de 40 blocos de perguntas. O SHA256 dos fluxos é c6273853a1e95da9861a5d3d32001b22e332070e95ffc7f34e80fe1e9f01fc10. Todas as 5002 posições conferem.

## Diferencial em Object Pascal

| Ano | Primeiro dia | Fecho | Dias lidos | Costeletas | Meses | Regressos a meses interrompidos | Chamadas |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | −36378304 | −36373688 | 4617 | 7 | 38 | 4468 | 4 |
| 0 | −36383647 | −36378305 | 5343 | 6 | 47 | 5188 | 4 |
| −1 | −36387500 | −36383648 | 3853 | 6 | 44 | 3710 | 4 |

Para C=−15055671, três chamadas iniciais a CalendarDateSpaghetti com cache anual vazia e nove consultas por ResolverComDiagnostico com a estrutura presente. O primeiro dia, o interior e o fecho foram lidos, incluindo correção na igualdade com a abertura do ano seguinte. Os intervalos e os fluxos já estavam preparados. As 13813 leituras diárias passaram pela interface da estrutura, com 13366 regressos a meses interrompidos. O verificador recompôs o percurso de referência, confirmou a âncora e os últimos três anos no seletor normativo e inverteu as partições, os nomes, os comprimentos e a tecedura. Foram 52 controlos do anel por perfil.

Passaram seis recusas com zero estruturas na cache. A abertura do ano −1 pertence a −2 e esgota este orçamento. Na fundação os 4244 dias, a assinatura e o fecho são idênticos nos dois modos de compilação, SHA256 d32f1cd2c9b94012e8a08af72d66dd35506090775111f3ba9173f4bcbe78a505.

| Procedimento | Processos | Segundos | RSS máximo em KiB |
|---|---:|---:|---:|
| Preparar fluxos | 40 | 1,22–15,80 | 2060 |
| Rever posições | 1 | 0,39 | 6344 |
| Fundação nos dois modos | 2 | 11,76–17,26 | 112308 |
| Recusas | 1 | 0,70 | 6996 |
| Extrair datas | 3 | 8,08–17,28 | 184004 |
| Inverter estruturas | 3 | 6,04–14,56 | 16768 |

FPC 3.2.2 com -B -O2 -Cr -Co, sete compilações. Os 50 processos medidos terminaram com saída 0 e stderr vazio. Respeitados 2 GiB, 384 MiB por preparador paralelo e 120 s ou 30 s conforme a função. Há avisos de compilação, entre eles seis no novo verificador sobre conversões de mensagens e inicialização dos dois vetores globais. Os cálculos e as comparações de calendário foram executados em Pascal. A verificação suplementar de integridade e cruzamento de TSV usou Python.

## Limite e continuação

A prova dos casos 45–47 aplica-se à versão de QA com memória preparada. A V5 consultou a agenda da V4 antes de produzir os fluxos. A próxima prova deverá descobrir as perguntas a partir da âncora, usando apenas intervalos do produtor, sem agenda, posições ou resultados externos. Confrontar o resultado só depois da preparação. Permanecem a integração normal e as [demais reservas da auditoria](STAGE55_AUDITORIA_20261212.md). Sem aceitação global, decisão 8, fusão, main ou publicação.
