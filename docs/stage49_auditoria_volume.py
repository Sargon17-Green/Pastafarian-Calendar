"""Posição lexicográfica por integração em ordem crescente, sem tabela de sufixos.

Em cada prefixo, W é o número de ordenações dos n símbolos já abertos
que começam com uma letra inferior à próxima da palavra dada. Consumir
essa letra deixa uma cadeia fixa de n-1 símbolos por inserir antes do
próximo fecho de mês novo, de volume b^(n-1)/(n-1)!. Na base dividida
a^p/p!·(b-a)^q/q!, W multiplica os coeficientes q=0..n-1. Agregam-se
graus distintos por q, porque a transformação do mês seguinte m leva
q a todo 0..q+m-1 com peso C(q+m-2,m-2), independentemente de p.
Somar o coeficiente q=0 após o último mês equivale a recuperar, em cada
grau N, a contagem N! vezes o seu volume em a=b=1.
"""
from math import comb


def rank_volume(meses, palavra):
    if len(palavra) != sum(meses):
        raise ValueError("comprimento")
    r = []
    parcelas = [[] for _ in range(len(meses)+1)]
    for x in palavra:
        i = x-1
        if not 0 <= i <= len(r) or i >= len(meses):
            raise ValueError("ordem de abertura")
        n = 0
        w = 1
        for k, v in enumerate(r):
            if v:
                if k < i:
                    w *= comb(n+v-1, v-1)
                elif n:
                    w *= comb(n+v-2, v-1)
                else:
                    w = 0
                n += v
        if w and n:
            parcelas[len(r)].append((n,w))
        if i == len(r):
            r.append(meses[i])
        if not r[i] or (r[i]==1 and any(r[:i])):
            raise ValueError("multiplicidade ou ordem de fecho")
        r[i] -= 1

    d = []
    for j, termos in enumerate(parcelas):
        tamanho = max((n for n,w in termos), default=0)
        d.extend([0] * (tamanho-len(d)))
        if termos:
            fim = [0] * (tamanho+1)
            for n,w in termos:
                fim[n] += w
            a = 0
            for q in reversed(range(tamanho)):
                a += fim[q+1]
                d[q] += a
        if d and j < len(meses):
            m = meses[j]
            a = 0
            for q in reversed(range(len(d))):
                a += d[q] * comb(q+m-2, m-2)
                d[q] = a
            d = [a] * (m-1) + d
    return 1 + (d[0] if d else 0)


if __name__ == "__main__":
    import sys
    from pathlib import Path
    from stage49_tecedura_oracle import PERFIS
    if len(sys.argv) != 2:
        raise ValueError("Indique o TSV já validado pelo oráculo.")
    casos = 0
    for linha in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        v = linha.split("\t")
        if v[0] not in ("ITEM", "FLUXO"):
            continue
        m = PERFIS[int(v[1])-1]
        pos = int(v[2 if v[0]=="ITEM" else 4])
        if pos != rank_volume(m, list(map(int, v[-1].split(",")))):
            raise ValueError("Posição inversa divergente")
        casos += 1
    if casos != 25:
        raise ValueError("Amostra incompleta")
    print("POSICOES_POR_VOLUME=25")
