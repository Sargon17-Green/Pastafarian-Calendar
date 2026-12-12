# Etapa 51 — remendo 25 aceite no âmbito delimitado

Data de verificação 2026-12-12. Ramo Object-Pascal+Português, decisão 13.

## Provas verificadas

- Código `0dc91d748c6d32a2a48a6efcbc7a7f76e48e7dd0`, árvore `dc0ab7499501f724e0a8ba4f5020fb42ed82d305`, pai `cacc4677ab9cc6e186ed9a175eb6dd3634049cb2`. Recibos conferidos.
- [Execução Native 48989055485](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989055485) e tarefa 150679117205, tentativa 1, sucesso. O fluxo só permite a primeira tentativa no pai exato. Catálogo 48989055200 com sucesso. Dos 11 fluxos automáticos consultados, 11 tinham sucesso nos metadados. Não se infere auditoria dos ZIP dos fluxos paralelos.
- FPC 3.2.2 com -Cr -Co e limite de espaço de endereços de 2 GiB. Limites de compilação e execução de 120 s cada e oráculo de 30 s. Execução em 0:01.01, RSS máximo 684 KiB, saída zero e stderr vazio.
- [Artefacto 16622718896](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989055485/artifacts/16622718896), 957541 bytes, SHA256 recalculado `effcb6f4b291fe13e920a2221d8a9ed3a0111bdd0524cb6d9b92c7e029b63266`, igual aos metadados e ao registo de envio. CRC e UTF-8 64/64, 9 manifestos cobrindo exatamente 55 entradas. TSV com 47821 linhas, SHA256 `540ab42f869b7232abeea1a994379a7d8a3bf749269f383706311ee9c996c1b3`. SHA256 do manifesto `ef717fa23c05e45a7bbe380af8fc77ac343ae800402c43d020e816a71e52bfda`.
- Regressões 43–50 com TSV e saídas dos oráculos idênticos aos artefactos aceites. Nenhuma nova execução manual.

## Resultado e fronteira

A contagem inclusiva do mês no alvo passou em todos os 47820 dias das 25 teceduras. O palpite legado continua executado, com as mesmas 446 coincidências e 47374 divergências registadas. As linhas diárias são idênticas às testemunhas da descoberta 25, agora com o dia calculado pelo remendo. A auditoria local em ordem inversa reconstituiu os ordinais até 1 em todas as 740 subsequências mensais. As 59 recusas cobrem 50 alvos exteriores e nove teceduras inválidas. O resultado confirma o dia mensal no contrato testado.

Última etapa aceite 51. A seguir, etapa52 descoberta26. Sem fusão, alteração de main ou publicação.
