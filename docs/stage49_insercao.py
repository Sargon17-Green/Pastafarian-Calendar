"""Ensaio autónomo do remendo 24. Só a biblioteca padrão do Python."""
from hashlib import sha256
from math import comb
from resource import getrusage, RUSAGE_SELF
from time import perf_counter
import json
import sys

sys.set_int_max_str_digits(30000)


def divisao(a, b):
    q, r = divmod(a, b)
    assert not r and b > 0
    return q


def tabela(m):
    # n só pode crescer em m[j]-1 ao abrir j.
    maximos = [0]
    for tamanho in m:
        maximos.append(maximos[-1] + tamanho - 1)
    f = [None] * (len(m) + 1)
    f[-1] = [1] * (maximos[-1] + 1)
    for j in reversed(range(len(m))):
        linha = []
        coef = 1
        soma = 0
        for n in range(maximos[j] + 1):
            soma += coef * f[j+1][n + m[j] - 1]
            linha.append(soma)
            coef = divisao(coef * (n+m[j]-1), n+1)
        f[j] = linha
    return f


def obter(m, f, pos):
    if not 1 <= pos <= f[0][0]:
        raise ValueError("posição fora do domínio")
    r = []
    a, n, j = 1, 0, 0
    palavra = []
    for _ in range(sum(m)):
        bloco = f[j][n-1] if n else 0
        total_aberto = a * bloco
        if pos > total_aberto:
            assert j < len(m)
            pos -= total_aberto
            a *= comb(n+m[j]-2, m[j]-2)
            n += m[j]-1
            r.append(m[j]-1)
            j += 1
            palavra.append(j)
            continue
        # Filtrar pela maior letra em cada iteração. Os prefixos menores
        # são exatamente as inserções que não começam com essa letra.
        s = n
        i = j-1
        while s > r[i]:
            menores = divisao(a * (s-r[i]), s-1)
            subtotal = menores * bloco
            if pos > subtotal:
                pos -= subtotal
                a -= menores
                break
            a = menores
            s -= r[i]
            i -= 1
        assert r[i] > 0 and a > 0
        r[i] -= 1
        n -= 1
        palavra.append(i+1)
    assert pos == 1 and n == 0 and a == 1
    return bytes(palavra)


def inverso(m, f, palavra):
    # Recalcular a contagem dos abertos diretamente, sem a pesquisa
    # descendente da função obter. Multiplicar os coeficientes binomiais
    # das inserções e impor a restrição do primeiro símbolo < i.
    r, pos = [], 1
    assert len(palavra) == sum(m)
    for x in palavra:
        i = x - 1
        assert 0 <= i <= len(r) and i < len(m)
        n, a = 0, 1
        for k, v in enumerate(r):
            if not v:
                continue
            if k < i:
                a *= comb(n+v-1, v-1)
            elif n:
                a *= comb(n+v-2, v-1)
            else:
                a = 0
            n += v
        if n:
            pos += a * f[len(r)][n-1]
        if i == len(r):
            r.append(m[i])
        assert r[i] > 0 and (r[i] > 1 or not any(r[:i]))
        r[i] -= 1
    assert len(r) == len(m) and not any(r)
    return pos


def controlo():
    # Enumeração de todas as 34650 palavras com as multiplicidades 4,4,4.
    legais = []
    total = 0
    def visita(w, r):
        nonlocal total
        if not any(r):
            total += 1
            if (w.index(1) < w.index(2) < w.index(3) and
                    w.rindex(1) < w.rindex(2) < w.rindex(3)):
                legais.append(w)
            return
        for i in range(len(r)):
            if r[i]:
                r[i] -= 1
                visita(w + bytes([i+1]), r)
                r[i] += 1
    visita(b"", [4,4,4])
    m = (4,4,4)
    f = tabela(m)
    assert total == 34650 and len(legais) == 1301 == f[0][0]
    for p, w in enumerate(legais, 1):
        assert obter(m, f, p) == w and inverso(m, f, w) == p
    return {"enumeradas": total, "legais_e_posicoes": len(legais)}


def caso(m):
    t = perf_counter()
    f = tabela(m)
    dt = perf_counter() - t
    c = f[0][0]
    if m == (6,123,123):
        assert c == 10833957994079260705755737601438586150242245131059118829223333146120866657711848624
    minimo = b"".join(bytes([i+1])*v for i, v in enumerate(m))
    ordem = bytes(range(1,len(m)+1))
    maximo = ordem + b"".join(bytes([i+1])*(m[i]-2) for i in reversed(range(len(m)))) + ordem
    res = {}
    for nome, pos in (("primeira", 1), ("meio", (c+1)//2), ("ultima", c), ("grande", 2**64+1)):
        a = perf_counter()
        w = obter(m, f, pos)
        b = perf_counter()
        if nome == "primeira":
            assert w == minimo
        if nome == "ultima":
            assert w == maximo
        assert inverso(m, f, w) == pos
        d = perf_counter()
        res[nome] = {"sha256_bytes_1_a_k": sha256(w).hexdigest(),
                     "unrank_s": round(b-a,6), "inverso_s": round(d-b,6)}
    for p in (0, c+1):
        try:
            obter(m, f, p)
        except ValueError:
            continue
        raise AssertionError("posição inválida aceite")
    return {"ano":sum(m), "meses":m, "celulas":sum(map(len, f)),
            "digitos":len(str(c)), "sha256_contagem_decimal":sha256(str(c).encode()).hexdigest(),
            "contagem":str(c) if len(str(c)) < 500 else None,
            "tabela_s":round(dt,6), "posicoes":res, "recusas":2,
            "pico_acumulado_kib":getrusage(RUSAGE_SELF).ru_maxrss}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Ativar asserções.")
    inicio = perf_counter()
    print(json.dumps(controlo()), flush=True)
    for perfil in ((6,123,123), (6,)*47, (123,)*46+(120,)):
        print(json.dumps(caso(perfil)), flush=True)
    print(json.dumps({"total_s":round(perf_counter()-inicio,6)}))
