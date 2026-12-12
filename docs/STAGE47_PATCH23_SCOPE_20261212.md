# Etapa 47 — remendo 23: contrato do backend virtual

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE
OWNER_DECISION=13
BASE_HEAD=ad5a8bfe0cef203309448a75d4f31ddc1edab0f8
STAGE46_ACCEPTANCE=ACEITE_EM_AMBITO_DELIMITADO
STAGE47_IMPLEMENTATION=NOT_STARTED
STAGE47_ACCEPTANCE=NOT_ACCEPTED

A decisão 13 do proprietário de 2026-12-12 revoga a pausa administrativa depois da aceitação de uma etapa. A antiga decisão A delimitou a descoberta 23; não impede agora o remendo 23 que é a etapa seguinte do itinerário de 55 etapas. Preservam-se o registo da etapa46, SHA testado 6ea33b231180f306c28a39206e17e7173ee6bdd1, execução48852566717, artefacto16559835391 e todas as provas. A antiga unidade src/Stage46MonthLengthsDiscovery.pas blob2969e57713860c3cb6dee82d35f181a715ae0154 permanece intacta.

## Fonte e contrato

Texto original recuperado de 06-implementation-prompt.md na biblioteca do proprietário, linhas878–889 e 4349–4354; mapa canónico das etapas. Texto lido, identidade dos bytes originais não reivindicada. O remendo23 exige VirtualLegacyList: count por DP exata e itemAt1 por unrank lexicográfico exato. Não substituir a estratégia histórica de materialização nem eliminar a sua proteção.

- L inteiro 252..5778, K inteiro 3..47, 4K<=L<=123K. Cada vetor contém K valores de 4..123, soma L. Ordem lexicográfica crescente, rank 1-based BigInt.
- DP: D(0,0)=1, D(0,s≠0)=0; D(j,s)=sum D(j-1,s-x), x=4..123; valores fora de intervalo zero. Janela deslizante exata pode reduzir o custo a O(KL) operações BigInt, sem enumerar todos os vetores.
- itemAt1: validar 1<=rank<=count antes de qualquer acesso; para cada posição percorrer x viável em ordem crescente e subtrair D(restantes,s-x) enquanto rank excede o bloco; conservar o rank no bloco escolhido. Nenhuma conversão do rank para inteiro fixo. Manter interface conceptual de lista, acesso por rank e lista histórica separada, sem alocar a família completa.
- Testes: mesmos 228 perfis e 10 entradas inválidas da etapa46; comparar count com inclusão-exclusão independente; todas as 7047 posições das famílias materializadas; nos 138 perfis recusados pela estratégia histórica testar primeiro/último e interior determinístico, inversão rank/unrank por contagem independente de prefixos, rank0/count+1 rejeitados, e consulta repetida sem mutação. Em particular 279/3, 280/3, 5778/47, 3000/47; 5781 fora do domínio. Antes do Native fixar matriz e medir limite de alocação DP real, não confundir limite inferior matemático com RSS.
- Preservar regressões 43,44,45,46 e catálogo; FPC3.2.2 -Cr -Co, AS2GiB, compilação/execução120s, oráculo30s, guardas e recibos; adjudicar SHA/run/job/artifact, ZIP/CRC/manifest, stderr e limites. Nenhuma integração completa alegada.

Contrato técnico inicial preparado; implementação e Native NOT_RUN. Prosseguir autonomamente com decisões 11/13, sem alterar a API canónica, avançar para etapa48 apenas após aceitação efetiva da47. Sem main, fusão ou publicação.
