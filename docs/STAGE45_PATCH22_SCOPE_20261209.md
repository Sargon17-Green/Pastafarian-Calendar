# Etapa 45 — remendo 22: nomes distintos por posição

Base de trabalho: ramo `Object-Pascal+Português`, HEAD de entrada `0e090a0acf0d5f601f01ac1531d8970dedad7882`. A Etapa 44 permanece aceite apenas na fronteira delimitada da descoberta; o seu gerador legado, o catálogo congelado e o oráculo normativo não são alterados.

## Contrato

- Entrada: quantidade (K), com (6 \le K \le 17), e posição inteira positiva de base 1.
- Domínio: (1 \le R \le P(17,K)=17!/(17-K)!). A contagem e todos os cálculos de rank usam `TBigInt`; o espaço de posições é idêntico ao legado.
- Saída: vetor de comprimento (K), sem índices repetidos, com índices canónicos entre 1 e 17. A ordem é a ordem lexicográfica das permutações parciais.
- Unrank: em cada posição, o tamanho do bloco é (P(n-1,s)), em que (n) é a quantidade de índices ainda disponíveis e (s) o comprimento do sufixo. O quociente escolhe o índice disponível; o resto determina a posição no bloco seguinte. Não se materializa a família.
- Compatibilidade: calcular também a sequência do gerador legado, sem a modificar. Só é permitido devolver o resultado legado quando comprimento e todos os índices, posição a posição, coincidirem com a permutação distinta. Igualdade de prefixo, de conjunto ou apenas ausência de repetições não basta.
- Texto: resolver os índices pelo catálogo português congelado; o texto não participa na ordenação nem no rank.

## Oráculo independente e testes

O oráculo Python não executa nem importa Pascal. Recebe as sequências emitidas, reconstrói independentemente o legado por dígitos de base 17 e calcula o rank lexicográfico inverso da saída distinta pela quantidade de valores ainda disponíveis menores que cada índice:
[
R=1+\sum_{i=0}^{K-1} d_i\,P(16-i,K-i-1).
]
A saída só é aceite quando esse rank reconstruído é exatamente a posição pedida.

Matriz de 6.181 posições: primeiras 512 posições, mediana inferior, penúltima e última para cada (K=6\ldots17), mais uma posição específica adicional para (K=6). Dez entradas inválidas têm de ser rejeitadas. Três controlos isolados exercitam o desvio: sequência integral igual, diferença apenas no último índice e comprimentos diferentes. O oráculo também verifica catálogo, índices distintos, decisão do retorno legado e resumo integral.

## Regressões e limites

O mesmo fluxo executa novamente as sondas independentes das Etapas 43 e 44 no novo SHA. FPC 3.2.2 com `-Cr -Co`; memória virtual máxima de 2 GiB; 120 s por compilação e execução; 30 s por oráculo. O artefacto deve conter recibo de checkout, logs, TSVs, saídas dos oráculos e manifestos SHA-256.

Esta etapa não declara integração do calendário completo, não altera `PastafariCalendar.pas`, não modifica a Etapa 44, não antecipa a Etapa 46 e não autoriza fusão, alteração de `main` ou publicação.
