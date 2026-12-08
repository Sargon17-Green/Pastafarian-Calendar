# Etapa 40 / DISCOVERY20 — alvo original do molho estrutural

## Origem e limites

Contrato geral: 06-implementation-prompt.md, versão 1, linhas 851–858 e 4272–4285. A linha congelada específica deste ramo não foi recuperada. A etapa 39 foi aceite em âmbito limitado; esta etapa não implementa o remendo 20 nem constrói o calendário completo.

## Contrato verificável

A entrada é o dia do cálculo C, o alvo original T e o ano selecionado. A extensão de produção reproduz a chamada antiga real a MolhoProducaoPatch16(C,T), sem substituir T por abertura+1. A saída é o estado completo do molho (seis tigelas e ordem da gota 46). Não inserir este valor dependente de T na cache da etapa 39, cuja chave e guardas permanecem intactas. Não introduzir chamada fantasma nem redirecionamento para o primeiro dia antes da etapa 41.

O ensaio usa o ano 5000 real, obtido pelo seletor existente para C=-15055671, e quatro alvos internos: abertura+1, abertura+2, abertura+17 e fecho. O oráculo normativo independente já existente calcula o molho tanto para T como para abertura+1. Comparar todas as seis tigelas e os seis elementos da ordem: a execução antiga tem de coincidir com o oráculo para T em todos os casos; no primeiro dia tem de coincidir também com a referência estrutural; pelo menos um dos três restantes deve divergir da referência estrutural. Registar os valores decimais completos, incluindo os controlos e as divergências efetivamente observadas; não presumir contagens de divergências antes da execução. Uma divergência do ensaio é uma reprodução limitada do contrato, não prova de uma falha histórica encontrada no ramo.

FPC 3.2.2, verificações de intervalo e overflow, 2 GiB de memória virtual, 120 s de compilação e 120 s de execução. Recibo de commit, árvore, pai, blobs, versão, código de saída, saída integral e manifesto SHA-256. As fontes preexistentes e o oráculo ficam intactos. A aceitação depende do resultado Native e das regressões pertinentes; sem integração completa de CalendarDate, sem fusão ou publicação.
