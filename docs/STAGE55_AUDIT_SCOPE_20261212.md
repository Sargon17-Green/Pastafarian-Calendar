# Etapa 55 — auditoria independente de equivalência e recuperação

Base aceite `9ffc77a1ac6cef8d96d81e589c7e4874b553dbbd`. Não se altera a produção. As unidades de ensaio são Etapa55Fronteiras e Etapa55Rondas. Decisões 11 e 13. Última etapa aceite 54.

## Critérios congelados antes do ensaio

A secção 14 de 06-implementation-prompt.md exige 55 casos, diferenciais auxiliares e controlos A–O. A prova desta execução é parcial. Um resultado positivo da sonda nunca autoriza sozinho a aceitação da etapa 55 ou a aplicação da decisão 8.

1. Exigir que src permaneça idêntico ao da integração aceite. Compilar separadamente com QA_ETAPA54 para ativar apenas a injeção documentada de falhas. A regressão da etapa 54 compila a mesma fonte sem esse símbolo.
2. Em Pascal comparar SAVE, subtração, todas as 720 permutações, 1440 perguntas circulares, 16 seleções curtas e 16 largas, 64 nomes e índices, os portões 0, ±1 e ±2, as famílias de 5000, 5001 e 4999 e as recusas em ±4097. Verificar os comprimentos sintéticos 252 e 5778, e a rejeição de 5779 a 5781. Preservar os diferenciais das famílias nas regressões 43–53.
3. Comparar três pares de dias contra o oráculo Pascal do próprio ramo. Verificar as pedras, as gotas, as leituras, as taças, as ordens, as mexidas e os fluxos. O traço das 174 rondas provém de PastafariCalendar. A máquina SauceWithScars expõe o resultado final. Exercitar cada uma das 58 rondas com uma falha recuperável, duas falhas com EInvalidOp e reentrada limpa, comparando o estado final e a ordem.
4. Confrontar as 14 consultas com a reconstrução independente dos 70 campos e 14 palpites. Alterar registo do percurso e métricas. Verificar as guardas de cálculo, abertura e fecho. Exigir sete recuperações, nove acertos e cinco ausências. Antes de gravar na cache esgotar o orçamento na fase 40 e exigir zero entradas. Esgotar o orçamento também na fase 80, exigir uma entrada conservada e verificar a resposta seguinte. Recusar inteiro malformado. Inverter a inserção de duas estruturas já confirmadas e comparar as leituras concorrentes de duas instâncias com as isoladas e as assinaturas antes e depois.
5. Oráculo de teste sem acesso ao executável, recorrendo às funções matemáticas de QA do próprio ramo. Previsão do TSV com 785 bytes e SHA256 b0421a762a60eaa9f2126c3b0b0ce572fb7766c0fd3c241c2ab5756a48fce35a. O controlo negativo que trocou 22 por 23 no primeiro dia de mês foi rejeitado. Confirmar o TSV integral, incluindo ordem de linhas e LF final.

## Limite dos casos 45–47

A produção parte de Year5000 e só recua um ano de cada vez. Os anos 1, 0 e −1 exigem, respetivamente, 4999, 5000 e 5001 retrocessos. Cada ano consome pelo menos seis intervalos. Mesmo usando os dois sentidos, 8192 intervalos são insuficientes para os mínimos 29994, 30000 e 30006. Há também 1024 transições na procura histórica, com um único passo corretivo possível na igualdade de abertura. Não substituir o percurso por uma estimativa, uma entrada de cache ou uma renumeração.

Para o dia de cálculo da fundação, a abertura do ano 5000 tem índice −4. O máximo teórico é 682 retrocessos. O modelo de QA calcula até à primeira família de candidatos incompleta, sem aceder a um portão proibido. Exigir 480 retrocessos e a abertura −4088 do ano 4520. Esta previsão matemática não corresponde a uma execução Pascal de 480 anos.

## Restrições da prova

As rotinas de produção são Pascal. A verificação externa de TSV e as regressões utilizam Python. A regra final sobre outros ambientes de execução não pode ser certificada para o processo inteiro. O arranque regista sempre uma entrada interna e não existe comutador global do registo nem de idioma. Inverter a cache verifica essa estrutura, sem presumir outro registo configurável. O teste com duas instâncias não prova ausência universal de corridas. A auditoria histórica, linguística e do percurso dos 26 defeitos mantém-se separada dos resultados funcionais.

Regressões 43–54 e catálogo preservados. FPC 3.2.2 -Cr -Co, 2 GiB de espaço de endereços, 120 s para compilar, 120 s para a sonda e 30 s para cada oráculo. Adjudicar a execução automática pelo SHA, tarefa, registo, recibos, ZIP, CRC, manifestos e resultados. Sem integração completa, fusão, alteração de main ou publicação.
