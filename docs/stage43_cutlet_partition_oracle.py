"""Oráculo: enumeração de separadores pequenos e busca por subsequências grandes."""
import csv, itertools, math, sys
from functools import lru_cache

def partes(g, cortes):
    p=(0,*cortes,g)
    return [b-a for a,b in zip(p,p[1:])]

def grande(g,k,o,r):
    # Contar subconjuntos por decisão incluir/excluir, não pelos blocos Pascal.
    @lru_cache(None)
    def f(i,faltam,visto):
        if faltam<0 or faltam>g-i: return 0
        if i==g: return int(faltam==0 and visto)
        return f(i+1,faltam-1,visto or i==o)+f(i+1,faltam,visto)
    n=f(1,k-1,o==0)
    assert 1<=r<=n
    cortes=[]; faltam=k-1; visto=o==0
    for i in range(1,g):
        bloco=f(i+1,faltam-1,visto or i==o)
        if r<=bloco:
            cortes.append(i); faltam-=1; visto=visto or i==o
        else: r-=bloco
    assert faltam==0 and visto and r==1
    return n,partes(g,cortes)

with open(sys.argv[1],encoding="utf-8") as arquivo:
    linhas=iter(csv.reader(arquivo,delimiter="\t")); total=0
    for g in range(6,13):
        for k in range(6,g+1):
            antiga=list(itertools.combinations(range(1,g),k-1))
            for o in range(g):
                familia=[c for c in antiga if o==0 or o in c]
                n=len(familia)
                assert n==math.comb(g-1,k-1) if o==0 else n==math.comb(g-2,k-2)
                for r,c in enumerate(familia,1):
                    assert list(map(int,next(linhas)))==[g,k,o,n,r,*partes(g,c)]
                    total+=1
    assert total==17832
    for o in (0,1,68,136):
        g,k=137,17
        n=math.comb(g-1,k-1) if o==0 else math.comb(g-2,k-2)
        assert n>2**63-1
        for r in (1,n//2,n):
            cnt,p=grande(g,k,o,r)
            assert cnt==n
            assert list(map(int,next(linhas)))==[g,k,o,n,r,*p]
            total+=1
    assert next(linhas,None) is None and total==17844
with open(sys.argv[2],encoding="utf-8") as arquivo:
    assert arquivo.read().splitlines()==["EXTREMOS_E_EXTERIORES\t4"]+[f"REJEICAO\t{i}" for i in range(1,9)]
print("linhas=17844 pequenas=17832 grandes=12 rejeicoes=8/8 extremos_exteriores=4/4 inesperados=0")
