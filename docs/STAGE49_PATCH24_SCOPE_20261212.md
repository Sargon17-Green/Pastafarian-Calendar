# Etapa 49 — investigação do remendo 24, aberta em 2026-12-12

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE
BASE_HEAD=6ad977c9f373e24d38ce8461401f2b18958ec9a7
LAST_COMPLETED_STAGE=48
STAGE49_ACCEPTANCE=NOT_ACCEPTED
NATIVE=NOT_RUN

Decisão 13: abertura imediatamente após aceitação verificada da etapa 48, sem pausa administrativa. Fonte original já lida: 06-implementation-prompt.md, linhas891–902, anexo A §19 linhas2808–2860 e anexo B §16 linhas4365–4403; recuperação textual sem alegação de identidade dos bytes. Preservar a escolha local da etapa48 como ghost e retornar ghost apenas quando idêntico integralmente a correct. Correct exige contagem DP exata, rank 1-based BigInt e unrank lexicográfico da família legal. Comprimentos 4..123, K3..47, ano252..5778. Não alterar domínio, sem integração alegada.

## Recorrência e risco comprovado

Estado c_i = ocorrências emitidas do mês i. A transição c_i -> c_i+1 exige capacidade, e se for abertura (c_i=0), o predecessor i-1 já deve estar aberto; se for fecho (c_i=l_i-1), o predecessor deve estar fechado. O primeiro mês não tem predecessor. Base C(l)=1; C(c) é a soma BigInt de C(c+e_i) sobre transições permitidas. Unrank lexicográfico subtrai contagens de blocos, sem converter rank para inteiro fixo.

Para o perfil válido K47, comprimentos todos6, ano282, são alcançáveis e completáveis pelo menos 5^47 estados distintos com todos os meses abertos e nenhum fechado: abrir 1..47, emitir as ocorrências interiores necessárias, depois completar as interiores restantes e fechar em ordem. Cada c_i pertence a 1..5. O limite inferior é 710542735760100185871124267578125 estados. Mesmo 1 byte por estado excede 2GiB. Isso refuta a viabilidade da enumeração explícita integral por vetor de contadores sob o limite, não prova que todo algoritmo exato seja inviável. Não executar experiência condenada a exceder recursos, não substituir por aproximação nem restringir silenciosamente o contrato.

## Experiência local executada

Código reproduzível: docs/stage49_dp_feasibility.mjs, executado como função JavaScript isolada nesta sessão; não é produção Pascal nem Native. Limite de 200000 células por tabela; tabelas inversa e anterior exatas com BigInt e testes de rank/unrank. Enumeração de multiconjuntos sem poda de legalidade no microcaso (4,4,4), ano12, fora do domínio de calendário e apenas controlo matemático. Perfil válido (6,123,123), ano252, K3, confrontado com contagem anterior e ranks 1, meio, último, 2^64+1. Recusas 0 e count+1 verificadas.

```json
{
  "limite_celulas": 200000,
  "casos": [
    {
      "comprimentos": [
        4,
        4,
        4
      ],
      "celulas": 125,
      "contagem": "1301",
      "ranks": [
        "1",
        "651",
        "1301"
      ],
      "enumerados": 34650,
      "legais": 1301,
      "recusas": 2
    },
    {
      "comprimentos": [
        6,
        123,
        123
      ],
      "celulas": 107632,
      "contagem": "10833957994079260705755737601438586150242245131059118829223333146120866657711848624",
      "ranks": [
        "1",
        "5416978997039630352877868800719293075121122565529559414611666573060433328855924312",
        "10833957994079260705755737601438586150242245131059118829223333146120866657711848624",
        "18446744073709551617"
      ],
      "enumerados": 0,
      "legais": 0,
      "recusas": 2
    }
  ],
  "limite_inferior_perfil_47x6": "710542735760100185871124267578125",
  "conclusao": "QA local exato; domínio integral não demonstrado"
}
```

## Próximo trabalho autorizado

Investigar contagem de extensões lineares do poset das cadeias mensais com cadeias de primeiras e últimas ocorrências, decomposição/compressão de estados e alternativas exatas. Comparar com a referência pequena, medir memória/tempo e só então criar candidato Pascal com limites explícitos, sem alterar o ghost. Incluir testes independentes de contagem, rank inverso, extremos, >UInt64, rejeições, igualdade integral (legal mas diferente também exige correct), regressões43–48, FPC3.2.2 -Cr -Co, AS2GiB, 120s compilação/execução e 30s oráculo. O microcaso não é prova de viabilidade integral. A etapa 49 permanece aberta, sem Native ou aceitação; não iniciar etapa50. Sem main, fusão ou publicação.
