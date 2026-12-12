# Etapa 49 — remendo 24 aceite no âmbito delimitado

Data de verificação 2026-12-12. Ramo Object-Pascal+Português, decisão 13.

## Provas verificadas

- Código `3c3d08f73f4919498936c53ef862e98df5bc8a6d`, árvore `24736f287c4de79953f22a63be2159a2630567f1`, pai `effad1cc6349a7b5a080370446d3bdccfd664df9`. Recibos conferidos.
- [Execução Native 48988262940](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988262940) e tarefa 150676654427, tentativa 1, sucesso. O fluxo só permite a primeira tentativa no pai exato. Catálogo 48988262854 com sucesso. Dos 11 fluxos automáticos consultados, 11 tinham sucesso nos metadados. Não se infere auditoria dos ZIP dos fluxos paralelos.
- FPC 3.2.2 com -Cr -Co e limite de espaço de endereços de 2 GiB. Limites de compilação e execução de 120 s cada e oráculo de 30 s. Execução em 0:12.64, RSS máximo 205468 KiB, saída zero e stderr vazio.
- [Artefacto 16622053918](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988262940/artifacts/16622053918), 391632 bytes, SHA256 recalculado `254a7004e2350c6e0c438dbe46d3185dc99d3c05f430665fc08a59f75494e0ed`, igual aos metadados e ao registo de envio. CRC e UTF-8 48/48, 7 manifestos cobrindo exatamente 41 entradas. TSV com 37 linhas, SHA256 `61c3aba30993dfd990fdb0b384e90c15d3c829aa38272253920b34f0a0de1afe`. SHA256 do manifesto `8628c58de4fd8771f73682478a33c8cffd434187d9a5b056794223ff7bb7a6cc`.
- Regressões 43–48 com TSV e saídas dos oráculos idênticos aos artefactos aceites. Nenhuma nova execução manual.

## Resultado e fronteira

A contagem por inserção crescente e as contagens Pascal coincidiram nos cinco perfis. A DP de sufixos usada na seleção preserva o legado, que por si só pode violar a ordem de abertura ou de fecho, ou escolher outra posição legal. Só a igualdade integral permite devolver o legado. Os três controlos exercitaram identidade, primeira divergência no dia 193 e legado ilegal. A consulta 4 com selo 32 passou pelo seletor do ramo sobre um molho de teste.

Foram verificadas 20 posições explícitas e cinco fluxos (47820 dias), incluindo 2^64+1, extremos e meio. Todos os fluxos da matriz exigiram o desvio. Foram recusados 15 ranks e 13 entradas inválidas. O perfil máximo de 5778 dias usou 131929 células e deu 9478 algarismos. O antigo limite inferior de 5^47 aplica-se à enumeração de estados, que não foi executada. Os dois avisos de compilação provêm de BigInt.pas já existente.

Para além do oráculo em CI, a auditoria local de volumes sobre os bytes nativos confirmou 25/25 ranks sem a tabela de sufixos. Reproduzir com `timeout 30s python3 docs/stage49_auditoria_volume.py caminho/actual.tsv` após a validação estrutural do oráculo. O TSV tem o mesmo SHA256 da previsão sintética local. Esta aceitação cobre a tecedura, sem afirmar equivalência de todo o calendário.

Última etapa aceite 49. A seguir, etapa50 descoberta25. Sem fusão, alteração de main ou publicação.
