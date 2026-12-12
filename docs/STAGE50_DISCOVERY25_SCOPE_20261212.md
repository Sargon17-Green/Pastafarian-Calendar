# Etapa 50 — descoberta 25 do dia mensal

Base aceite `8085fbccd140ebe316a180aa75e249671b5aaae6`. O único novo módulo de produção é `src/Stage50MonthDayDiscovery.pas`. Decisões 11 e 13. Última etapa aceite 49.

O remendo 25 em 06-implementation-prompt.md, linhas 903–909, 2993–3002, 4429–4432 e 4589–4609, identifica o palpite histórico como alvo menos primeiro dia do ano mais um. A hipótese de que esse ordinal também dá o dia mensal ignora dias de outros meses. Nesta descoberta só se executa o palpite. A contagem correta fica exclusivamente nos testes.

A sonda lê as 25 teceduras validadas pela etapa 49 no próprio trabalho Native. SHA256 de entrada obrigatório 61c3aba30993dfd990fdb0b384e90c15d3c829aa38272253920b34f0a0de1afe. Cada caso começa em zero ou num inteiro positivo ou negativo de módulo 10^38+19. Testar cada dia, primeiro−1 e fim+1. O oráculo agrupa as posições de cada mês. Previsão anterior à execução de 47820 dias, 446 coincidências e 47374 divergências explicadas, 50 recusas exteriores. Exigir causa e valores exatos linha a linha. O sucesso da descoberta demonstra o erro do legado, sem o corrigir.

Regressões 43–49 e catálogo preservados. FPC 3.2.2 -Cr -Co, 2 GiB de espaço de endereços, 120 s para compilar, 120 s para a sonda e 30 s para cada oráculo. Adjudicar a execução automática pelo SHA, tarefa, registo, recibos, ZIP, CRC, manifestos e resultados. Sem integração completa, fusão, alteração de main ou publicação.

## Correção da verificação de origem

A execução 48988695183, tarefa 150678028617, em 7e04e3e711cf43c0e9c674ca0e3d89fff239475c parou antes de compilar. Artefacto 16622134918, 904 bytes, SHA256 725110a4d5698f9c29b4e7184709cb8aecc0fd1455f8051d15ffd8406c520c5e conferido, CRC 4/4 e dois recibos com manifestos verificados. O padrão de documentos da etapa 49 encontrou a auditoria de volumes que só foi adicionada no commit de aceitação. A comparação dos ficheiros de teste originais continua ancorada no SHA testado, a de todos os documentos da etapa 49 passa também pelo SHA de aceitação. A nova execução exige que todo o código, os testes e o oráculo da etapa 50 sejam idênticos ao primeiro candidato. Mantém-se a prova de única unidade nova desde a aceitação anterior. Nenhuma conclusão sobre Native resulta do primeiro trabalho.
