# Etapa 54 — integração do calendário e do molho aceite no âmbito delimitado

Data de verificação 2026-12-12. Ramo Object-Pascal+Português, decisão 13.

## Provas verificadas

- Código `0af6850cd32bebc603b8f98f42ee8cc86acd0513`, árvore `f9b11ed47d3c608f5838c4faa0b73d00f93ba7a0`, pai `613753b7ce97ede9abd46174abdba02886076a37`. Recibos conferidos.
- [Execução Native 48990857410](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48990857410) e tarefa 150684800132, tentativa 1, sucesso. O fluxo só permite a primeira tentativa no pai exato. Catálogo 48990857428 com sucesso. Dos 7 fluxos automáticos consultados, 7 tinham sucesso nos metadados. Não se infere auditoria dos ZIP dos fluxos paralelos.
- FPC 3.2.2 com -Cr -Co e limite de espaço de endereços de 2 GiB. Limites de compilação e execução de 120 s cada e oráculo de 30 s. Execução em 0:35.03, RSS máximo 189612 KiB, saída zero e stderr vazio.
- [Artefacto 16624245286](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48990857410/artifacts/16624245286), 966347 bytes, SHA256 recalculado `bc7656c12ece6f37b8dfe3fb1a840779c125303014026b50d6c830ea9e2fdc59`, igual aos metadados e ao registo de envio. CRC e UTF-8 88/88, 12 manifestos cobrindo exatamente 76 entradas. TSV com 10 linhas, SHA256 `da62f82817c84c860b13db6357e1462e226a10c7dfe7da8c30095e2e0540cecc`. SHA256 do manifesto `f8926470358c5f4bbf69efd6b11796c0073f4cf38e123614c9f12237f01295ec`.
- Regressões 43–53 com TSV e saídas dos oráculos idênticos aos artefactos aceites. Nenhuma nova execução manual.

## Resultado e fronteira

Nove consultas, 45 campos corretos, quatro acertos de cache, cinco construções e nove palpites históricos. Os três controlos adicionais passaram. O TSV é byte a byte igual ao do primeiro candidato e à previsão independente. Os dois novos testes verificaram a estimativa 5005 sem efeito na âncora 5000 e o piso negativo na abertura. A sonda compara os nomes pelos índices no catálogo congelado e confirma a via pública.

O compilador assinalou seis avisos. Dois são antigos em BigInt e um em Stage33YearSelection. Em Stage54Sauce, a atribuição de GotaMoida ocorre no fim da moagem antes de entrar na ordenação de uma gota, e a restauração conserva esse valor. As duas conversões de texto afetam a mensagem de esgotamento. Os avisos ficam registados para a auditoria. Não se demonstrou ausência universal de falhas.

A integração delimitada conserva o cálculo de portões e as seleções já aceites, com o molho da etapa 33 nesses cálculos e SauceWithScars na construção anual. A verificação integral dos 26 percursos, da recuperação, da independência e dos anos distantes pertence à etapa 55. Mantêm-se as guardas de 4096 portões por sentido e 1024 transições da procura histórica.

Última etapa aceite 54. A seguir, etapa55 auditoria independente. Sem fusão, alteração de main ou publicação.
