# Etapa 44 — descoberta 22: nomes repetidos

Fonte geral: 06-implementation-prompt.md, versão 1, secções 10–12 e 14, remendo 22 (linhas 867–875 e 4312–4340). A linha específica congelada não foi recuperada. A etapa 43 delimitada está aceite; base documental 501e2fe8e205e87bee2fca8ec7f5ce18e17972f1.

A antiga geração recebe a posição normativa de base 1, entre 1 e P(17,K), com 6≤K≤17. Converte posição menos um para dígitos de base 17, do menor peso para o maior, e devolve os nomes canónicos correspondentes (índice = dígito + 1). Não há remoção de nomes usados; não aplicar a correção nesta etapa. Catálogo português congelado preservado. A unidade nova é uma fronteira delimitada que recebe posição já escolhida; não integra molho, selo 22 ou seletor estrutural completo. Reconstrução normativa do legado, não prova histórica da falha.

A sonda chama efetivamente o gerador e compara em QA com a permutação parcial de NormativeOracle já existente. Python verifica posição por inversão de cada sequência distinta, reconstrução da base 17 e texto UTF-8 dos nomes, sem executar unrank Pascal. Matriz: 512 primeiras posições + mediana inferior + penúltima + última para cada K=6..17, e uma posição de seis dígitos distintos em K=6. 6181 posições ao todo. Modelo independente prevê 6174 repetições, 7 sequências distintas na posição errada, 0 coincidências nesta amostra; sete rejeições inválidas. Não inferir inexistência de coincidências na família inteira. Divergências esperadas são RED semântico, não falhas do processo de diagnóstico.

Aceitação exige FPC3.2.2 com -Cr -Co, Native e oráculo coincidentes, manifesto, CRC e SHA-256, regressões disponíveis. Limites: memória virtual 2 GiB, compilação e execução 120 s cada, oráculo 30 s. Não antecipar remendo 22 (etapa 45), fusão ou publicação.
