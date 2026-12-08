"""Validação independente da estrutura e dos resultados emitidos pelo ensaio."""
import csv
import sys

with open(sys.argv[1], encoding="utf-8", newline="") as f:
    linhas = list(csv.reader(f, delimiter="\t"))
assert len(linhas) == 54, len(linhas)
assert linhas[0] == ["ANO", "-15055671", "5000", "-15057703", "-15053459"]
abertura, fecho = map(int, linhas[0][3:])
alvos = [abertura+1, abertura+2, abertura+17, fecho]
referencias = {}
contagem = 0
for i, alvo in enumerate(alvos):
    inicio = 1 + 13*i
    diferencas = 0
    for k in range(12):
        tipo, caso, dia, pos, real, oracle, ref = linhas[inicio+k]
        assert (tipo, int(caso), int(dia), int(pos)) == (
            "TIGELA" if k%2==0 else "ORDEM", i, alvo, k//2+1)
        a, o, r = map(int, (real, oracle, ref))
        assert a == o
        if i==0:
            referencias[k] = r
        assert referencias[k] == r
        diferencas += a != r
    assert linhas[inicio+12] == ["CASO", str(i), str(diferencas)]
    if i==0:
        assert diferencas == 0
    contagem += diferencas > 0
assert 1 <= contagem <= 3
assert linhas[-1] == ["ETAPA40_DIVERGENCIA_REPRODUZIDA", str(contagem)]
print(f"ETAPA40_VERIFICADA campos=48 casos=4 divergentes={contagem}")
