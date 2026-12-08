"""Oráculo independente: separadores e enumeração exaustiva, sem código Pascal."""
import csv, itertools, math, sys
rows = iter(csv.reader(open(sys.argv[1], encoding="utf-8"), delimiter="\t"))
total = red = green = 0
for g in range(6,13):
    for k in range(6,g+1):
        n = math.comb(g-1,k-1)
        for r, cuts in enumerate(itertools.combinations(range(1,g),k-1),1):
            p = (0,*cuts,g)
            expected = [g,k,n,r,*[b-a for a,b in zip(p,p[1:])]]
            assert list(map(int,next(rows))) == expected, expected
            total += 1
            for gate in range(1,g):
                if gate in cuts: green += 1
                else: red += 1
            # Controlos: sem portão interior, a família inteira é válida.
            assert len(cuts)==k-1 and sum(expected[4:])==g
g,k=137,17
n=math.comb(g-1,k-1)
assert list(map(int,next(rows))) == [g,k,n,1,*([1]*(k-1)),g-k+1]
assert list(map(int,next(rows))) == [g,k,n,n,g-k+1,*([1]*(k-1))]
assert next(rows,None) is None
assert red>0 and green>0 and n>2**63-1
print(f"linhas={total+2} divergencias={red} coincidencias={green} contagem_maxima={n}")
