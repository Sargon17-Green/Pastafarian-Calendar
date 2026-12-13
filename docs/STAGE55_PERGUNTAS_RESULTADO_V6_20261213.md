# Etapa 55 — descoberta sem agenda confirmada em QA

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE  
BASE_PRODUCAO=d9e5399bf33aa47c57c3fd57eb9e523169e01638  
ULTIMA_ETAPA_ACEITE=54  
ETAPA55=NOT_ACCEPTED

Em 13 de dezembro de 2026, o [ensaio V6](STAGE55_PERGUNTAS_V6_20261213.md) passou no SHA fa51dd3d42d6dea5a91a0f019313a196f95d454a. Árvore fda7c61bf1f73f5820f033613f10335935ec9056, pai a33f0ba1cd3cbc3dd564556ff2b170f35cf2cb27. Mesmos src e test da V5. Conferidos os recibos, os registos e a primeira tentativa de [Native 49109213538, tarefa 151064860479](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49109213538/job/151064860479) e do [catálogo 49109213472, tarefa 151064860031](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49109213472/job/151064860031), ambos concluídos com sucesso. O catálogo não gera artefacto.

[ZIP da V6](../qa/etapa55/provas/perguntas-v6.zip), [artefacto 16674551875](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49109213538/artifacts/16674551875), 1068188 bytes, SHA256 92be7156bfb89c49c8073c7a1293e4ecdda5b2b50d79b39e45274f228ecd2779 igual aos metadados e ao registo da tarefa. CRC 71/71 e manifesto 70/70 sem omissões, SHA256 ff47bfb9cecda0066d5d3f269c09eed9ef049d82d7cf9c3d6293d5c044fc1d08. Os doze resumos dos prefixos também conferem. [Resumos dos três ZIP de prova](../qa/etapa55/provas/arquivos.sha256).

## Resultado

- Apenas os 721 lotes p da [V4](STAGE55_CADEIA_RESULTADO_V4_20261213.md) entraram na preparação inicial. Doze reconstruções desde 5000. Onze acrescentaram 448 fluxos cada e a última acrescentou 74. Nenhum salto anual. Só depois da preparação se extraíram a agenda e os dados de confronto.
- Os 5002 fluxos coincidiram com os 40 blocos da [V5](STAGE55_CONSULTAS_RESULTADO_V5_20261213.md). SHA256 c6273853a1e95da9861a5d3d32001b22e332070e95ffc7f34e80fe1e9f01fc10. Conferidos em Pascal o vínculo da pergunta à abertura anterior, a posição por aritmética decimal, 30211 candidatos e cinco sobreposições.
- Cinco recusas explícitas com saída 3 e memória preservada. Respetivamente 447, 1, 0, 0 e 448 linhas anteriores à recusa por falta, pergunta alterada, selo, direção e excesso.
- Nos três anos, uma consulta inicial ao penúltimo dia e três leituras com cache anual quente. As estruturas, as 13813 linhas diárias e as três inversões coincidiram byte a byte com a V5. Cada ano teve ainda 52 controlos do anel. Os doze acessos públicos nesta campanha não são 13813 chamadas à função pública.

| Procedimento | Processos medidos | Segundos | RSS máximo em KiB |
|---|---:|---:|---:|
| Descobrir perguntas | 12 | 4,60–26,20 | 4284 |
| Conferir agenda | 1 | 0,04 | 2940 |
| Extrair | 3 | 5,14–10,59 | 184020 |
| Inverter | 3 | 4,24–10,09 | 16764 |

FPC 3.2.2 com -B -O2 -Cr -Co, 2 GiB e limites por processo de 120 s e 30 s. Os 19 processos medidos tiveram saída zero e stderr vazio. As cinco recusas foram controladas separadamente com limite de 30 s, sem medição individual de RSS. Resolvidos os seis avisos da unidade de inversão introduzida na V5. O compilador ainda emitiu avisos nas dependências anteriores.

## Reserva de aceitação

A descoberta deixou de depender da agenda anual. Mantêm-se o cálculo da fundação, a memória de intervalos produzida na V4 e a opção de compilação isolada. O fluxo V6 coordenou séries e preparou variantes de recusa em shell. Houve verificações suplementares em Python. A secção 2 do contrato original impede certificar exclusividade integral de linguagem. Prosseguir com verificações e casos adversos em Pascal, incluindo consultas junto a todos os portões interiores. A [auditoria](STAGE55_AUDITORIA_20261212.md) e a integração habitual continuam abertas. Sem decisão 8, fusão, main ou publicação.
