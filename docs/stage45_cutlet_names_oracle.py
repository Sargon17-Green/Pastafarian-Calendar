"""Oráculo independente por inversão lexicográfica das permutações parciais."""
import csv
import math
import sys

NOMES = [
    "bronze", "raposa", "rim", "Lagash", "pensamento",
    "quatro partes de nove", "Palgurash", "junça", "aglomerado",
    "escorpião", "cinza", "trigo", "rio", "riso", "Acade",
    "chifre", "o boião vazio",
]

def legado(k, posicao):
    q = posicao - 1
    resultado = []
    for _ in range(k):
        q, digito = divmod(q, 17)
        resultado.append(digito + 1)
    assert q == 0
    return resultado

def rank_distinto(sequencia):
    disponiveis = list(range(1, 18))
    k = len(sequencia)
    rank0 = 0
    for i, valor in enumerate(sequencia):
        if valor not in disponiveis:
            raise AssertionError("A saída contém um índice repetido ou inválido")
        menores = sum(1 for candidato in disponiveis if candidato < valor)
        rank0 += menores * math.perm(len(disponiveis) - 1, k - i - 1)
        disponiveis.remove(valor)
    return rank0 + 1

def verificar_resumo(caminho, esperado):
    with open(caminho, encoding="utf-8") as arquivo:
        linhas = arquivo.read().splitlines()
    assert linhas[:-1] == ["DESVIO\t3"] + [
        f"REJEICAO\t{i}" for i in range(1, 11)
    ], linhas[:-1]
    resumo = list(map(int, linhas[-1].split("\t")[1:]))
    assert resumo == esperado, (resumo, esperado)

contagens = [0, 0, 0, 0]
total_linhas = 0
with open(sys.argv[1], encoding="utf-8", newline="") as arquivo:
    linhas = iter(csv.reader(arquivo, delimiter="\t"))
    for k in range(6, 18):
        total = math.perm(17, k)
        posicoes = list(range(1, 513)) + [total // 2, total - 1, total]
        if k == 6:
            posicoes.append(1 + 5 + 4 * 17 + 3 * 17**2 + 2 * 17**3 + 17**4)
        for posicao in posicoes:
            linha = next(linhas)
            assert len(linha) == 4 + 3 * k, linha
            kk, nn, rr, retorno_legado = map(int, linha[:4])
            assert (kk, nn, rr) == (k, total, posicao)
            antigo = list(map(int, linha[4:4+k]))
            atual = list(map(int, linha[4+k:4+2*k]))
            nomes = linha[4+2*k:]
            esperado_antigo = legado(k, posicao)
            assert antigo == esperado_antigo, (k, posicao, antigo, esperado_antigo)
            assert len(set(atual)) == k and all(1 <= x <= 17 for x in atual)
            assert rank_distinto(atual) == posicao, (k, posicao, atual)
            iguais = antigo == atual
            assert retorno_legado == int(iguais), (k, posicao, retorno_legado, iguais)
            assert atual == (antigo if iguais else atual)
            assert nomes == [NOMES[x-1] for x in atual]
            contagens[0 if iguais else 1] += 1
            if len(set(antigo)) < k:
                contagens[2] += 1
            elif not iguais:
                contagens[3] += 1
            total_linhas += 1
    assert next(linhas, None) is None
assert total_linhas == 6181
esperado = [total_linhas, *contagens]
verificar_resumo(sys.argv[2], esperado)
print(
    f"linhas={total_linhas} retorno_legado={contagens[0]} "
    f"retorno_distinto={contagens[1]} legado_repetido={contagens[2]} "
    f"legado_distinto_errado={contagens[3]}; rejeicoes=10/10; "
    "decisoes_desvio=3/3; inesperados=0"
)
