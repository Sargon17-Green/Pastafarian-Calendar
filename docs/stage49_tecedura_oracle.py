"""Etapa 49: auditoria por inserções, rank inverso e resposta modular direta."""
import hashlib
import math
import sys
from pathlib import Path

sys.set_int_max_str_digits(12000)
M = 2**127 - 1
PERFIS = ([6, 123, 123], [4, 4, 122, 122], [6]*47, [64]*39 + [63]*8,
          [123]*46 + [120])


def exigir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def inserir(meses):
    """Histograma da primeira posição do último mês inserido."""
    hist = [1]
    dias = 0
    for m in meses:
        novos = [0] * (dias + m + 1)
        prefixo = 0
        for j, quantidade in enumerate(hist):
            # Após j símbolos antigos, a primeira posição nova é j+1.
            # A última posição global também pertence a este mês.
            prefixo += quantidade
            novos[j+1] = prefixo * math.comb(dias-j+m-2, m-2)
        hist = novos
        dias += m
    return sum(hist)


def sufixos(meses):
    """Continuações de uma subsequência fixa dos meses abertos."""
    limites = [0]
    for m in meses:
        limites.append(limites[-1] + m - 1)
    tabela = [None] * (len(meses)+1)
    tabela[-1] = [1] * (limites[-1]+1)
    for u in reversed(range(len(meses))):
        m = meses[u]
        linha = []
        acumulado = 0
        for r in range(limites[u]+1):
            # Classificar pela quantidade de símbolos antigos após a
            # primeira ocorrência nova. O último novo fecha após os antigos.
            acumulado += math.comb(r+m-2, m-2) * tabela[u+1][r+m-1]
            linha.append(acumulado)
        tabela[u] = linha
    return tabela


def inverso(meses, palavra, tabela):
    """Somar prefixos lexicograficamente menores, sem executar unrank."""
    exigir(len(palavra) == sum(meses), 'Tamanho incorreto')
    restantes = list(meses)
    abertos = fechados = 0
    posto = 1
    for mes in palavra:
        x = mes-1
        exigir(0 <= x < len(meses) and restantes[x] > 0, 'Mês ou multiplicidade')
        exigir(x <= abertos, 'Ordem de abertura')
        if restantes[x] == 1:
            exigir(x == fechados, 'Ordem de fecho')
        if x > fechados:
            # Para começar por mês menor que x, inserir os ativos <x
            # forçando a última posição. A partir de x também preservar
            # a primeira posição. Todas as aberturas restantes são maiores.
            s, fator = 0, 1
            for i in range(fechados, abertos):
                r = restantes[i]
                s += r
                fator *= math.comb(s-1-(i >= x), r-1)
            posto += fator * tabela[abertos][s-1]
        if x == abertos:
            abertos += 1
        restantes[x] -= 1
        if restantes[x] == 0:
            fechados += 1
    exigir(fechados == len(meses) and not any(restantes), 'Restos após o ano')
    return posto


def legado(meses, primeiro, passo):
    restantes = list(meses)
    saida = []
    k = len(meses)
    for dia in range(sum(meses)):
        inicio = ((primeiro-1 + passo*dia) % M) % k
        i = next((inicio+j) % k for j in range(k) if restantes[(inicio+j) % k])
        restantes[i] -= 1
        saida.append(i+1)
    return saida


def escolher(n, primeiro, passo):
    base = 1
    valor = 0
    j = 0
    while j == 0 or base < n:
        valor += ((primeiro-1 + passo*j) % M) * base
        base *= M
        j += 1
    limite = base - base % n
    if valor >= limite:
        valor = 0 if passo == 1 else limite-1
    return valor % n + 1


def auditar(caminho):
    dados = Path(caminho).read_bytes()
    linhas = iter(dados.decode('utf-8', 'strict').splitlines())

    def ler(tipo, *campos, extra=0):
        partes = next(linhas, '').split('\t')
        cabecalho = [tipo, *map(str, campos)]
        exigir(len(partes) == len(cabecalho) + extra and
               partes[:len(cabecalho)] == cabecalho, 'Linha inválida em ' + tipo)
        return partes[len(cabecalho):]

    def vetor(texto):
        valores = list(map(int, texto.split(',')))
        exigir(','.join(map(str, valores)) == texto, 'Vetor fora do formato decimal')
        return valores

    total = 0
    for ident, meses in enumerate(PERFIS, 1):
        n = inserir(meses)
        tabela = sufixos(meses)
        exigir(tabela[0][0] == n, 'Contagens independentes divergentes')
        celulas = sum(map(len, tabela[:-1]))
        ler('PERFIL', ident, n, celulas)
        for posto in (1, (n+1)//2, n, 2**64+1):
            palavra = vetor(ler('ITEM', ident, posto, extra=1)[0])
            exigir(inverso(meses, palavra, tabela) == posto, 'Rank inverso incorreto')
        primeiro, passo = (1, 1) if ident % 2 else (M, -1)
        posto = escolher(n, primeiro, passo)
        usou, texto = ler('FLUXO', ident, primeiro, passo, posto, extra=2)
        palavra = vetor(texto)
        exigir(inverso(meses, palavra, tabela) == posto, 'Rank incorreto no fluxo')
        igual = palavra == legado(meses, primeiro, passo)
        exigir(usou == str(int(igual)), 'Escolha incorreta do vetor legado')
        ler('RECUSAS', ident, 3)
        total += 5 * sum(meses)
        resumo = hashlib.sha256(str(n).encode('ascii')).hexdigest()
        print(f'Perfil {ident} dias={sum(meses)} células={celulas} algarismos={len(str(n))} '
              f'SHA256_decimal={resumo} legado_igual={int(igual)}')
        del tabela
    ler('CONTROLOS', 3)
    ler('INVALIDOS', 13)
    exigir(next(linhas, None) is None, 'Linhas excedentes')
    print(f'Perfis=5 itens=20 fluxos=5 posições={total} recusas=15 controlos=3 inválidos=13')
    print('SHA256_TSV=' + hashlib.sha256(dados).hexdigest())
    print('ETAPA49_PATCH24_DELIMITADO_PASS')


if __name__ == '__main__':
    exigir(len(sys.argv) == 2, 'Indique o caminho do TSV')
    auditar(sys.argv[1])
