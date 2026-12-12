# Etapa 55 — prova complementar em Object Pascal

## Sonda geral já verificada

Código 0c59afe4f992f3d71d278922309b2277a4fe3df9, árvore 795a76df1a38ca8e6b87fec0e5ea0a1c754c14bc, pai 9ffc77a1ac6cef8d96d81e589c7e4874b553dbbd. [Execução 48991509027](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48991509027), tarefa 150686910885, tentativa 1, sucesso. Catálogo 48991508887 e sete fluxos no total com sucesso nos metadados. Artefacto 16623882947, 969589 bytes, SHA256 recalculado 85d0fcfae9bfcdebf925a75e676cdfcd2fff1b60d2f2dafc7d053973d51abd4d, CRC e UTF-8 96/96, 13 manifestos para 83 entradas. TSV de 15 linhas idêntico à previsão, SHA256 b0421a762a60eaa9f2126c3b0b0ce572fb7766c0fd3c241c2ab5756a48fce35a. Regressões 43–54 idênticas nos TSV e resultados dos oráculos. FPC 3.2.2, verificações de limites e de sobrecarga aritmética ativadas, 24 avisos e uma nota na compilação. Execução da sonda em 97,10 s, RSS 110036 KiB, saída zero, stderr vazio.

As 14 consultas passaram com os 70 campos, 14 palpites, nove acertos, cinco ausências, sete recuperações e oito percursos registados. As verificações anteriores à linha de resumo incluem os dois esgotamentos do calendário, as 58 recuperações e 58 esgotamentos do molho, as reentradas, a ordem de inserção, as duas instâncias, 720 permutações, as 64 correspondências do catálogo, os seletores e as famílias de anos. A reconstrução externa chegou ao ano 4520 e encontrou a necessidade do portão −4097.

Esta primeira verificação usou também Python em QA, tal como as regressões anteriores. A secção 2 da especificação pede o próprio oráculo em Object Pascal. Os resultados anteriores conservam valor diagnóstico, mas não certificam essa exclusividade. Esta segunda prova usa apenas Object Pascal nas contas, comparações e dados de teste. Os programas de produção não chamam o oráculo. Os comandos de suporte compilam, executam e recolhem os registos.

## Nova prova e critérios

O âmbito são os sete pares distintos de cálculo e ano das etapas 54 e 55. Nenhuma alteração em src. Para cada par, um processo chama a entrada pública a frio, lê a assinatura da estrutura anual confirmada na cache e os campos de cada dia pela interface Ler. Confere os nomes reais e os dias na entrada pública a quente no alvo e nas duas extremidades, sem duplicar extremos coincidentes. A assinatura tem de se conservar byte a byte após cada série.

Outro processo localiza o ano através do oráculo Pascal do ramo, reconstrói a família de costeletas e os dois vetores de nomes e verifica por inclusão-exclusão acumulada a posição inversa dos comprimentos. Verifica o início, o fecho, as multiplicidades e a posição inversa da tecedura, sem recorrer ao seletor de tecedura da produção nem enumerar o produto dos comprimentos. Conta separadamente os dias por ocorrências, confere cada linha até ao fim de ficheiro e exige pelo menos um regresso a um mês interrompido em cada perfil.

A inversão percorre a palavra do fim para o início. Seja V a quantidade de projeções com a ordem de fechos exigida depois do símbolo observado. Se não se trata de uma abertura, há a cópias de símbolos menores e b cópias restantes do próprio símbolo. A massa que começa por um menor é V·a/b, porque reservar a primeira posição para um menor ou para o observado produz essa razão de coeficientes binomiais. Se a for zero, a contribuição é nula. Se a for positiva e b zero, teria havido um fecho prematuro. Para recuperar a projeção anterior, somar essa massa a V e corrigir cada símbolo maior de multiplicidade r e prefixo anterior p pelo fator (p+r)/(p+1). Todas as divisões têm de ser exatas.

Quando se desfaz uma abertura, retira-se o fator binomial da inserção do novo mês. Atualiza-se a linha dos volumes de intercalação dos meses que ficaram por abrir. Conservam-se apenas duas linhas. As alternativas anteriores são os ativos, que consomem uma posição. O percurso deve terminar com volume unitário, projeção vazia e posição inversa exatamente igual à pedida pelo fluxo do selo 32. A inversão e a seleção direta partilham a identidade combinatória de inserção. Diferem no sentido do percurso, no estado armazenado e no cálculo dos blocos.

## Decisão 12 e limites

Manter o anel determinístico. Com início uniforme e sentido fixo, para N igual a 922, os 221 valores acima do último múltiplo de 922 vão todos para a posição 1 no sentido crescente ou para 922 no decrescente. Isto produz viés. Não se presume uniformidade dos dados reais. No caso largo desloca-se o número composto inteiro. Confirmar 52 posições e distâncias de rejeição, 45 por repetição limitada e sete por identidades algébricas, com 14 rejeições iniciais.

O primeiro processo tem 120 s por perfil e o oráculo 30 s por perfil, compilação de cada programa 120 s, 2 GiB de espaço de endereços, em sequência. Não se repete a sonda anterior, que ficou inalterada. A prova complementar não altera os limites de produção e não encerra a etapa 55.
