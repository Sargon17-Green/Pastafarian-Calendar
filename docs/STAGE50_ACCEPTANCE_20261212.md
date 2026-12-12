# Etapa 50 — descoberta 25 aceite no âmbito delimitado

Data de verificação 2026-12-12. Ramo Object-Pascal+Português, decisão 13.

## Provas verificadas

- Código `5f083681122e03864bc2e7e7eba18c7c3f706061`, árvore `d49cf445460e224e8bce25ca6470725950ed87d8`, pai `7e04e3e711cf43c0e9c674ca0e3d89fff239475c`. Recibos conferidos.
- [Execução Native 48988823187](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988823187) e tarefa 150678394998, tentativa 1, sucesso. O fluxo só permite a primeira tentativa no pai exato. Catálogo 48988823134 com sucesso. Dos 2 fluxos automáticos consultados, 2 tinham sucesso nos metadados. Não se infere auditoria dos ZIP dos fluxos paralelos.
- FPC 3.2.2 com -Cr -Co e limite de espaço de endereços de 2 GiB. Limites de compilação e execução de 120 s cada e oráculo de 30 s. Execução em 0:00.03, RSS máximo 692 KiB, saída zero e stderr vazio.
- [Artefacto 16622753285](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988823187/artifacts/16622753285), 674582 bytes, SHA256 recalculado `295b1d45833e20cd223d87519858c2ebe78162d41d9e6ed0d81ae41371b7fb5e`, igual aos metadados e ao registo de envio. CRC e UTF-8 56/56, 8 manifestos cobrindo exatamente 48 entradas. TSV com 47821 linhas, SHA256 `6beae45b8cc340d8d5e6efeba5997541b57856d4420ca5d75c80d4cdf75a8db5`. SHA256 do manifesto `5dffa291903ec05374d4a809d44040f2803ec5413dc6852fa753cea57bf3e44d`.
- Regressões 43–49 com TSV e saídas dos oráculos idênticos aos artefactos aceites. Nenhuma nova execução manual.

## Resultado e fronteira

A fórmula antiga devolveu o ordinal dentro do ano em todos os 47820 dias de 25 teceduras. A hipótese de continuidade falhou exatamente 47374 vezes. Houve 446 coincidências e 50 rejeições dos dias exteriores. Na segunda auditoria dos TSV, das divergências, 715 ocorreram na primeira ocorrência do mês e 46659 nas seguintes. Nenhuma divergência sem explicação. O palpite histórico fica intacto.

A interrupção no SHA 7e04e3e711cf43c0e9c674ca0e3d89fff239475c antecedeu a compilação. A causa e o ZIP parcial constam em docs/STAGE50_DISCOVERY25_SCOPE_20261212.md. O novo SHA só alterou esse documento e a verificação da origem no fluxo. A aceitação refere-se à demonstração histórica e não valida a fórmula para uso como dia mensal.

Última etapa aceite 50. A seguir, etapa51 remendo25. Sem fusão, alteração de main ou publicação.
