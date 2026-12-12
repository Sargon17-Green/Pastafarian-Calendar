"""Oráculo da etapa 54. Reconstrução integral dos nove casos sem dados Pascal."""
from functools import cache
from itertools import combinations, permutations
from math import comb, perm
from pathlib import Path
import sys

from stage49_insercao import tabela, obter, inverso

F = -15055671
M = 2**127 - 1
CASOS = ((F, F), (F, F-1), (F, F+1), (F, F),
         (F, -15057703), (F, -15053459), (F, -15053458),
         (F+1, F-1), (F-1, F+1))
ACERTOS = (0, 1, 1, 1, 0, 1, 0, 0, 0)
ORDENS = tuple(permutations(range(6)))
PRIMOS = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)


def guardar(x):
    return (x-1) % M + 1


def pedras():
    linha = (17, 29, 43, 71, 101)
    yield linha
    for i in range(2, 47):
        linha = tuple(guardar(x*x + PRIMOS[j]*linha[(j+1) % 5] +
                              (linha[j-1] if j else i))
                      for j, x in enumerate(linha))
        yield linha


PEDRAS = tuple(pedras())


def codigo(dia):
    return 2*abs(dia-F) + int(dia >= F)


@cache
def molho(c, t):
    a, b = codigo(c), codigo(t)
    d, l, s = abs(c-t)+1, a+b, 2+(t > c)-(t < c)
    # Histórico cronológico. A gota oculta de índice 1 é a mais recente.
    historico = []
    for k in range(7, 0, -1):
        p = PEDRAS[k-1]
        x = guardar(a + (2*k+1)*b + (3*k+1)*d + (4*k+2)*l + (4*k+4)*s + sum(p))
        for g in range(7):
            x = guardar(x*(x+3) + p[g % 5] + g+1)
        historico.append(x)
    tacas = [guardar((a+i*b+d+l+s+q*q)**2+i)
             for i, q in enumerate(PRIMOS[5:11], 1)]
    for i, p in enumerate(PEDRAS, 1):
        u, v, w = (historico[-j] for j in (1, 3, 7))
        x = guardar(sum(z*y for z, y in zip(p, (a, b, d, l, s))) + u+3*v+5*w + i)
        for j in range(11):
            x = guardar(x*x + sum(z*y for z, y in zip((x,u,v,w), PRIMOS[j:j+4]))
                        + p[j % 5])
        historico.append(x)
        ordem = ORDENS[(x-1) % 720]
        # Leituras em ordem circular, simultâneas por construção.
        roda = [tacas[h] for h in ordem]
        for j, h in enumerate(ordem):
            antes, depois = roda[j-1], roda[(j+1) % 6]
            adicional = guardar(x*x+p[j]*roda[j]+PRIMOS[j]*i) if j < 3 else 0
            y = roda[j] + 2*antes + 3*depois + adicional + x + p[j % 5]
            tacas[h] = guardar(y*y + 5*antes*depois + i*(j+1))
    for i in range(1, 13):
        z = guardar(sum(tacas)+149*i)
        giro = ORDENS[(z-1) % 720]
        roda = [tacas[h] for h in giro]
        for j, h in enumerate(giro):
            antes, depois = roda[j-1], roda[(j+1) % 6]
            y = roda[j] + 3*antes + 5*depois + z + i + (j+1)**2
            tacas[h] = guardar(y*y + 7*antes*depois)
    return tuple(tacas), ordem


def posicao(c, t, taca, selo, n):
    """Índice de base zero. Um bloco rejeitado termina nos extremos do anel."""
    assert n >= 1
    valores, ordem = molho(c, t)
    j = taca-1
    vizinha = ordem[(ordem.index(j)+1) % 6]
    x = guardar((valores[j]+selo+181)**2+179*valores[vizinha]+selo)
    passo = 2*(guardar((x+selo+194)**2+193*x+197*valores[5]) % 2)-1
    base, valor, k = 1, 0, 0
    while not k or base < n:
        valor += ((x-1+k*passo) % M)*base
        base *= M
        k += 1
    if valor >= base-base % n:
        return 0 if passo == 1 else n-1
    return valor % n


@cache
def portao(i):
    if i == 0:
        return F
    sinal = 1 if i > 0 else -1
    return portao(i-sinal) + sinal*(42+posicao(F, F+i, 1, 1, 922))


@cache
def ano(c, numero):
    # Margem demonstrável para os três anos da matriz, com intervalos >= 42.
    g = range(-280, 281)
    if numero == 5000:
        candidatos = [(i, j) for i in g if c-5778 <= portao(i) < c
                      for j in g if j-i >= 6 and c <= portao(j) <= portao(i)+5778]
        t, selo = c, 10
    elif numero == 4999:
        j, _ = ano(c, 5000)
        candidatos = [(i, j) for i in g if j-i >= 6 and portao(j)-portao(i) <= 5778]
        t, selo = portao(j), 12
    else:
        assert numero == 5001
        _, i = ano(c, 5000)
        candidatos = [(i, j) for j in g if j-i >= 6 and portao(j)-portao(i) <= 5778]
        t, selo = portao(i), 11
    candidatos.sort(key=lambda par: (portao(par[1])-portao(par[0]), par[0]))
    return candidatos[posicao(c, t, 1, selo, len(candidatos))]


def nomes(n, k, indice):
    universo = list(range(1, n+1))
    saida = []
    for restantes in reversed(range(k)):
        j, indice = divmod(indice, perm(len(universo)-1, restantes))
        saida.append(universo.pop(j))
    assert indice == 0
    return saida


def composicoes(d, k):
    # Inclusão-exclusão para a soma de k parcelas 4..123.
    if not k:
        return int(d == 0)
    s = d-4*k
    return sum((-1)**i * comb(k, i) * comb(s-120*i+k-1, k-1)
               for i in range(min(k, s//120)+1))


def comprimentos(d, k, indice):
    saida = []
    for j in reversed(range(k)):
        for x in range(max(4, d-123*j), min(123, d-4*j)+1):
            bloco = composicoes(d-x, j)
            if indice < bloco:
                saida.append(x)
                d -= x
                break
            indice -= bloco
        else:
            raise AssertionError("Posição sem composição mensal")
    assert d == indice == 0
    return saida


@cache
def estrutura(c, numero):
    i, j = ano(c, numero)
    primeiro = portao(i)+1
    d = portao(j)-portao(i)

    def escolher(taca, selo, n):
        return posicao(c, primeiro, taca, selo, n)

    k = 6+escolher(2, 20, min(j-i, 17)-5)
    # Os cortes internos em ordem lexicográfica induzem a ordem das parcelas.
    obrigatorios = {h for h in range(i+1, j) if portao(h) == c}
    opcoes = [x for x in combinations(range(i+1, j), k-1) if obrigatorios.issubset(x)]
    limites = (i,) + opcoes[escolher(2, 21, len(opcoes))] + (j,)
    cortes = tuple(map(portao, limites))
    costeletas = nomes(17, k, escolher(5, 22, perm(17, k)))
    minimo = (d+122)//123
    m = minimo+escolher(3, 30, min(47, d//4)-minimo+1)
    tamanhos = comprimentos(d, m, escolher(3, 31, composicoes(d, m)))
    f = tabela(tamanhos)
    rank = 1+escolher(4, 32, f[0][0])
    trama = obter(tamanhos, f, rank)
    assert inverso(tamanhos, f, trama) == rank
    meses = nomes(47, m, escolher(5, 33, perm(47, m)))
    return cortes, costeletas, trama, meses


def referencia(c, t):
    i, j = ano(c, 5000)
    numero = 5000 + (t > portao(j)) - (t <= portao(i))
    cortes, costeletas, trama, meses = estrutura(c, numero)
    assert cortes[0] < t <= cortes[-1]
    k = next(h for h in range(len(costeletas)) if t <= cortes[h+1])
    palpite = t-cortes[0]
    mes = trama[palpite-1]
    dia = trama[:palpite].count(mes)
    return numero, costeletas[k], t-cortes[k], meses[mes-1], dia, palpite


def linhas():
    vistas = set()
    for ordem, ((c, t), acerto) in enumerate(zip(CASOS, ACERTOS), 1):
        numero, cost, dc, mes, dm, palpite = referencia(c, t)
        assert acerto == int((c, numero) in vistas)
        vistas.add((c, numero))
        yield '\t'.join(map(str, ('DATA', ordem, c, t, numero, cost, dc, mes, dm, acerto, palpite)))
    yield 'RESUMO\t9\t3'


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Ativar asserções para a auditoria')
    obtidas = Path(sys.argv[1]).read_text(encoding='utf-8').splitlines()
    previstas = list(linhas())
    assert len(obtidas) == len(previstas) == 10
    for i, (lida, esperada) in enumerate(zip(obtidas, previstas), 1):
        if lida != esperada:
            raise AssertionError(f'Linha {i} divergente. Obtida {lida!r}, prevista {esperada!r}')
    print('CASOS=9 CAMPOS=45 ACERTOS_CACHE=4 ESTRUTURAS=5 PALPITES=9 CONTROLOS=3')
    print('ETAPA54_INTEGRACAO_DELIMITADA_PASS')
