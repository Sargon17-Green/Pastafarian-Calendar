# Etapa 55 — receção entre processos verificada no âmbito da V2

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE  
ULTIMA_ETAPA_ACEITE=54  
ETAPA55=NOT_ACCEPTED

Em 13 de dezembro de 2026 conferi o [contrato](STAGE55_PREFIXOS_V2_20261213.md), o código, os registos e o artefacto. O ramo de produção continua em `d9e5399bf33aa47c57c3fd57eb9e523169e01638`. Os três commits adicionais da QA só acrescentaram oito ficheiros em documentação, fluxos e ensaios. As árvores de produção e teste permanecem `3a24e82d194bbfa4b3a99104207f9ac92bbad74e` e `bb088bb404feb89edce6eb7a671abab887f406b2`.

- Candidato `b94cbf30e66fda9fdee8777bd74e45f7119af9c2`, árvore `7bbf5b096e5b53c3e10f855e8bb218b6492c6211`, pai `313169d0fe9be99509be876cad615070b13a7796`. As cinco linhas do recibo conferem.
- [Native 49098455042, tarefa 151030825653](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49098455042/job/151030825653) e [catálogo 49098455045, tarefa 151030825376](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49098455045/job/151030825376), ambas na tentativa 1 e com sucesso no mesmo SHA. O catálogo confere a lista de ficheiros por resumo e não emite ZIP.
- [Artefacto 16669950609](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49098455042/artifacts/16669950609) com 9760 bytes. SHA256 recalculado `f8d5121bd1ca8933ccd95c80ebb625d5ee2906be6ef1e4239626ddc56aa9dfbd`, igual ao registo e à API. CRC e UTF-8 25/25. Manifesto completo 24/24, SHA256 `1c31d0a25ec24362923e4956812001c734c16576c2803b423c359cbdaac9b814`. TSV de receção com 196 linhas, SHA256 `ed6b3e11fdac1b6f5099842ffd955b9fb96d866ee53613087d0e22ba1aa6607e`.
- FPC 3.2.2, -B -O2 -Cr -Co, cinco avisos anteriores e uma nota na sonda. Teto de 2 GiB e 120 s por processo. Seis produtores em 1,69–1,70 s, RSS de 1192 KiB. Recetor em 19,88 s, RSS de 1140 KiB. Saída zero e stderr vazio em 7/7.
- Os dois prefixos cobrem 192 intervalos, 188 índices distintos e quatro sobreposições em ±32 e ±63. A soma desde a fundação reproduz os 189 portões, de −15102345 a −15005659. O recetor exigiu 11 recusas de lote, duas de portão, duas âncoras e seis transições. As seis linhas anuais mostram posições 3, 2, 5, 5, 4 e 1 em famílias de 5, 6, 5, 5, 6 e 4 candidatos, respetivamente. Conferidas ainda as adjacências e as posições a partir das distâncias dos portões.

O oráculo Pascal recalculou os intervalos. A comparação anual da V2 partilha o seletor original e o artefacto não contém cada candidato individual. A V3 deve guardar as listas completas, separar a sua reconstrução da seleção histórica e atravessar as guardas [identificadas na inspeção](STAGE55_GUARDAS_20261213.md). A aceitação destes ensaios não abrange os casos 45–47 nem a integração pública. A decisão 18 revogou a necessidade de nova autorização técnica aqui, mantendo as outras condições. Não se aplica ainda a decisão 8.
