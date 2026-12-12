# Etapa 51 — remendo 25 do dia mensal

Base aceite `cacc4677ab9cc6e186ed9a175eb6dd3634049cb2`. O único novo módulo de produção é `src/Stage51MonthDayPatch.pas`. Decisões 11 e 13. Última etapa aceite 50.

06-implementation-prompt.md, linhas 903–909, 2993–3002 e 4589–4609. Executar a função histórica da descoberta 25 e preservar o palpite no diagnóstico. Determinar o mês pela posição do alvo e contar todas as ocorrências desse mês desde o primeiro dia até ao alvo inclusive. O resultado é o ordinal dentro da subsequência mensal, inclusive quando há dias de outros meses entre ocorrências.

Usar todas as 25 teceduras da prova 49, ancoradas pelo SHA256 do TSV. O contador incremental de teste e o agrupamento independente das posições de cada mês têm de confirmar os 47820 dias sem divergência. Preservar o palpite nos 446 acertos e corrigir os 47374 erros. Rejeitar os 50 alvos exteriores e nove teceduras inválidas por tamanho, identificador, primeira ou última ocorrência, quantidade ou multiplicidade. A sonda guarda na última coluna de cada linha DIA o resultado real do remendo.

Regressões 43–50 e catálogo preservados. FPC 3.2.2 -Cr -Co, 2 GiB de espaço de endereços, 120 s para compilar, 120 s para a sonda e 30 s para cada oráculo. Adjudicar a execução automática pelo SHA, tarefa, registo, recibos, ZIP, CRC, manifestos e resultados. Sem integração completa, fusão, alteração de main ou publicação.
