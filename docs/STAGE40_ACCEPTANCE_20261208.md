# Etapa 40 — aceitação delimitada da descoberta 20

Data: 2026-12-08. Fonte ensaiada: `d60528b58530350337292cc571862bf9abdd4f87`; árvore `02a586d72111eba32b5df9997678b0ebb559b78a`; pai `684841d1509735bd0aa560e8bdbd511f4c8f1412`.

## Provas

- [Execução nativa](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48147220642), trabalho 147764347747, concluído com sucesso; FPC 3.2.2, -Cr -Co, saída 0, registo de execução vazio, cinco avisos de tipos geridos durante a compilação.
- [Artefacto](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48147220642/artifacts/16208618711): 3257 bytes; SHA-256 verificado independentemente `da1edfd47e1623f6f56f517c1668800ba353f4f21352d7761e798ba141ad18d3`; CRC 9/9, UTF-8 estrito e manifesto 8/8. SHA-256 do manifesto `faba9c6e5c3ad820311da319e2753e468a13d42766bd0eb19a1cf8b0bbd4b9a7`.
- Bloqueio de nomes: execução 48147220406, trabalho 147764347231, sucesso no mesmo SHA; sem artefacto por desenho.
- Verificação independente dos valores TSV: 48/48 iguais ao oráculo para o alvo original; divergências perante abertura+1: 0, 12, 12, 12. Total 36/48, três alvos divergentes. A referência fixa foi confirmada em todos os casos.
- Blobs da unidade, sonda e auditor Python verificados no repositório: `d4393401955d58da904cbc7c70f6734c88fdced9`, `b00cbffe474ef7dd0069fccfc10eef7c19454fb3`, `840d37facd1968cd34ad1534b68b1665f378762b`.

## Decisão e limites

Aceitação delimitada de DISCOVERY20 segundo o contrato registado: o ensaio chama a produção real com T original e confirma a diferença estrutural sem introduzir o remendo 20. O fluxo verificou ausência de alterações nas sete fontes preexistentes pertinentes desde a aceitação da etapa 39, incluindo a cache e o oráculo; o bloqueio de nomes passou. A regressão dinâmica da cache anteriormente aceite não foi executada novamente: o caminho novo não utiliza a cache e as fontes estão intactas. Não se declara uma nova aprovação dinâmica dessas regressões, nem prova histórica do defeito ou aceitação de CalendarDate completo. A linha congelada específica não foi recuperada; a origem continua a ser o contrato geral documentado.

Próximo passo: recuperar o contrato canónico PATCH20 da etapa 41, implementar o redirecionamento estrutural sem alterar a semântica do molho normal, conservar a descoberta e as guardas da cache; exigir comparação diferencial e regressões pertinentes antes da aceitação. Sem fusão ou publicação.
