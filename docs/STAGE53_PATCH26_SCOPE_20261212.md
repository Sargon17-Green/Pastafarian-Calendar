# Etapa 53 — remendo 26 do portão de abertura

Base aceite `ec2d4e86f2259b1399696338a299e224f1d8bb4b`. O único novo módulo de produção é `src/Stage53OpeningPatch.pas`. Decisões 11 e 13. Última etapa aceite 52.

06-implementation-prompt.md, linhas 912–926, 2573–2582 e 4226–4235. Conservar e executar a procura histórica de intervalo fechado. O percurso já efetuou todos os passos estritamente anteriores. Se o alvo for menor ou igual à abertura, resta exatamente a igualdade. O ano imediatamente anterior fecha nesse mesmo dia, tem duração positiva e contém o alvo em (abertura,fecho]. Validar continuidade, número e pertença antes de devolver. A procura para a frente conserva o fecho.

Exigir o mesmo prefixo de cada linha do TSV da etapa 52, com o respetivo SHA256 fixo. Validar pertença única nos 42 pontos, 36 procuras por comparação com a numeração, limites e índices de LocateYear, seis correções, 30 resultados conservados e quatro recusas. Os anos sintéticos dos testes de pertença não demonstram que o gerador percorra a distância até ao ano zero. Preservam-se os limites de 4096 portões por sentido e 1024 passos.

Regressões 43–52 e catálogo preservados. FPC 3.2.2 -Cr -Co, 2 GiB de espaço de endereços, 120 s para compilar, 120 s para a sonda e 30 s para cada oráculo. Adjudicar a execução automática pelo SHA, tarefa, registo, recibos, ZIP, CRC, manifestos e resultados. Sem integração completa, fusão, alteração de main ou publicação.
