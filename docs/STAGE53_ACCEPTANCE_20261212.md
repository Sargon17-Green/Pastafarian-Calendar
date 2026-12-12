# Etapa 53 — remendo 26 aceite no âmbito delimitado

Data de verificação 2026-12-12. Ramo Object-Pascal+Português, decisão 13.

## Provas verificadas

- Código `ee4ceea13fc97d340488b7ff13ea66ae2b5ed281`, árvore `b3f8430a3fe68571692ab0f45a8360c3faa01340`, pai `ec2d4e86f2259b1399696338a299e224f1d8bb4b`. Recibos conferidos.
- [Execução Native 48989651300](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989651300) e tarefa 150681013307, tentativa 1, sucesso. O fluxo só permite a primeira tentativa no pai exato. Catálogo 48989651203 com sucesso. Dos 11 fluxos automáticos consultados, 4 tinham sucesso nos metadados. Não se infere auditoria dos ZIP dos fluxos paralelos.
- FPC 3.2.2 com -Cr -Co e limite de espaço de endereços de 2 GiB. Limites de compilação e execução de 120 s cada e oráculo de 30 s. Execução em 0:12.13, RSS máximo 696 KiB, saída zero e stderr vazio.
- [Artefacto 16623775284](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989651300/artifacts/16623775284), 963502 bytes, SHA256 recalculado `52f9aa44c3a877be72982c4d18b475288ebf88c6a0b694a7e5d779eb55a1b821`, igual aos metadados e ao registo de envio. CRC e UTF-8 80/80, 11 manifestos cobrindo exatamente 69 entradas. TSV com 43 linhas, SHA256 `cb487771b7e5bb7af8a656cc46a51c4869612ba28b96ee82febe0ae4d8737749`. SHA256 do manifesto `7aa97f362d015526b0309ab5d89d268182039f464f0f9c85ae665978f748062e`.
- Regressões 43–52 com TSV e saídas dos oráculos idênticos aos artefactos aceites. Nenhuma nova execução manual.

## Resultado e fronteira

A execução preservou todas as colunas históricas da etapa 52 e produziu uma única pertença nos 42 pontos. As 36 procuras coincidiram com os números, limites e índices do percurso anteriormente aceite. As seis correções e 30 respostas conservadas coincidem com a previsão. Houve quatro recusas, sem divergência inesperada. A comparação local encontrou igualdade integral do TSV com a previsão. Não se generaliza aos anos distantes apenas testados por intervalos sintéticos. As restantes execuções paralelas ainda pendentes na consulta não são contadas como sucesso. A aceitação restringe-se ao fluxo Native que inclui as regressões 43–52 e ao catálogo.

Última etapa aceite 53. A seguir, etapa54 integração. Sem fusão, alteração de main ou publicação.
