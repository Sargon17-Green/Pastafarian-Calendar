# Etapa 52 — descoberta 26 aceite no âmbito delimitado

Data de verificação 2026-12-12. Ramo Object-Pascal+Português, decisão 13.

## Provas verificadas

- Código `39ec0eafc4461f6f51deabf98494c71732fdaa66`, árvore `0c2c7397bbd48cf5487aeff7713bfb22f889aa31`, pai `4f245478ef36574f1052d4ff479fce2fe39905e9`. Recibos conferidos.
- [Execução Native 48989374331](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989374331) e tarefa 150680128207, tentativa 1, sucesso. O fluxo só permite a primeira tentativa no pai exato. Catálogo 48989374229 com sucesso. Dos 11 fluxos automáticos consultados, 11 tinham sucesso nos metadados. Não se infere auditoria dos ZIP dos fluxos paralelos.
- FPC 3.2.2 com -Cr -Co e limite de espaço de endereços de 2 GiB. Limites de compilação e execução de 120 s cada e oráculo de 30 s. Execução em 0:07.33, RSS máximo 692 KiB, saída zero e stderr vazio.
- [Artefacto 16622459427](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989374331/artifacts/16622459427), 960503 bytes, SHA256 recalculado `0d4513e1d2513a574372e7c1e2a2e7095e5f060fe92e99f3342774bbeb784677`, igual aos metadados e ao registo de envio. CRC e UTF-8 72/72, 10 manifestos cobrindo exatamente 62 entradas. TSV com 43 linhas, SHA256 `5ea4d071e1c28443b14506b22056c21af1aa4490cb80b25980bcd4b5d2d184d7`. SHA256 do manifesto `4ca9a615d40ee5544959bf3f78715e0ddc885ddee4916c11dc3424f6c4f5251e`.
- Regressões 43–51 com TSV e saídas dos oráculos idênticos aos artefactos aceites. Nenhuma nova execução manual.

## Resultado e fronteira

Houve dupla pertença em todos os 14 portões comuns e em nenhum dos 28 vizinhos. O percurso histórico escolheu o ano errado em 6 das 36 procuras, sempre no portão de abertura ao recuar a partir de 5000. Exemplo com cálculo −15055672 e alvo −15059998, onde o percurso devolveu 4999 e o intervalo normativo pertence a 4998. Os seis pontos sintéticos avaliam apenas pertença. Quatro durações inválidas foram recusadas. A segunda leitura local do TSV reproduziu 30 acertos e 6 erros. O método anterior LocateYear ficou intacto e não se atribui este erro à sua implementação.

Última etapa aceite 52. A seguir, etapa53 remendo26. Sem fusão, alteração de main ou publicação.
