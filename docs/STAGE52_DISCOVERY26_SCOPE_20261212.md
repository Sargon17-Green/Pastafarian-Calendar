# Etapa 52 — descoberta 26 do portão de abertura

Base aceite `4f245478ef36574f1052d4ff479fce2fe39905e9`. O único novo módulo de produção é `src/Stage52OpeningDiscovery.pas`. Decisões 11 e 13. Última etapa aceite 51.

Em 06-implementation-prompt.md, linhas 912–926 e 2573–2582, a hipótese histórica inclui os dois extremos. Esperava-se que ambos os portões delimitassem o ano inclusivamente. Isso dá dupla pertença e altera o primeiro ano encontrado ao andar para trás. O método LocateYear da etapa 33, já verificado na 37, contém a condição correta. Não reverter esse método nem alegar uma falha preexistente nele. O novo caminho de descoberta usa o mesmo gerador real de anos e testa a hipótese histórica isoladamente, com limite de 1024 passos e os limites de portões existentes.

Cálculos em FOUNDATION−1, FOUNDATION e FOUNDATION+1. Construir os anos 4998 a 5002. Para cada uma das quatro fronteiras comuns consultar véspera, portão e dia seguinte. Dois pares sintéticos de anos −1/0 e 0/1 com portões ±(10^50+1) e durações 252 e 5778 testam apenas pertença. Previsão de 14 duplas pertenças entre 42 pontos, 6 anos errados nas 36 procuras reais e 4 intervalos inválidos rejeitados. Verificar em Python por intervalos discretos, proximidade do ano 5000 e âncora da etapa 38. Não criar remendo nesta descoberta.

Regressões 43–51 e catálogo preservados. FPC 3.2.2 -Cr -Co, 2 GiB de espaço de endereços, 120 s para compilar, 120 s para a sonda e 30 s para cada oráculo. Adjudicar a execução automática pelo SHA, tarefa, registo, recibos, ZIP, CRC, manifestos e resultados. Sem integração completa, fusão, alteração de main ou publicação.
