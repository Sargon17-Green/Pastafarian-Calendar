#!/usr/bin/env python3
"""Inclusão-exclusão cumulativa e enumeração independente da DP Pascal."""
import csv
import math
import sys
from functools import lru_cache
from pathlib import Path

def exigir(ok, msg):
    if not ok:
        raise AssertionError(msg)

@lru_cache(maxsize=32768)
def cumulativa(s, k):
    if s < 4*k:
        return 0
    if s >= 123*k:
        return 120**k
    if 2*s > 127*k:
        return 120**k - cumulativa(127*k-s-1, k)
    t = s-4*k
    return sum((-1)**j * math.comb(k,j)*math.comb(t-120*j+k,k)
               for j in range(min(k,t//120)+1))

def cardinalidade(s,k):
    return cumulativa(s,k)-cumulativa(s-1,k)

def rank_inverso(l,k,v):
    exigir(len(v)==k and sum(v)==l and all(4<=x<=123 for x in v), ("vetor",l,k,v))
    r=1
    for i,x in enumerate(v):
        j=k-i-1
        r+=cumulativa(l-4,j)-cumulativa(l-x,j)
        l-=x
    return r

def enumerar(l,k):
    if k==0:
        if l==0:
            yield ()
        return
    for x in range(max(4,l-123*(k-1)),min(123,l-4*(k-1))+1):
        for sufixo in enumerar(l-x,k-1):
            yield (x,)+sufixo

def matriz():
    return [(l,k) for k in range(3,48)
            for l in (252,253,(252+min(5778,123*k))//2,
                      min(5778,123*k)-1,min(5778,123*k))]+[(279,3),(280,3),(3000,47)]

def main():
    casos=matriz()
    exigir(len(casos)==len(set(casos))==228,"matriz")
    pequenos=grandes=itens=amostras=maiores64=pico=0
    with Path(sys.argv[1]).open(encoding="utf-8",newline="") as f:
        rows=csv.reader(f,delimiter="\t")
        for l,k in casos:
            n=cardinalidade(l,k)
            cap=min(l-4*k,123*k-l)
            celulas=sum(min(119*j,cap)+1 for j in range(k+1))
            pico=max(pico,celulas)
            exigir(0<celulas<=134256,("células",l,k))
            exigir(next(rows,None)==["PERFIL",str(l),str(k),str(n),str(celulas),
                                    str(n if n<=4096 else 0)],("perfil",l,k))
            if n<=4096:
                pequenos+=1
                c=0
                for r,v in enumerate(enumerar(l,k),1):
                    exigir(next(rows,None)==["ITEM",str(l),str(k),str(r),",".join(map(str,v))],
                           ("item histórico",l,k,r))
                    c+=1
                exigir(c==n,("cardinalidade enumerada",l,k))
                itens+=c
            else:
                grandes+=1
                ranks=[1,(n+1)//2,n]
                if n>=2**64+1:
                    ranks.append(2**64+1)
                    maiores64+=1
                for r in ranks:
                    row=next(rows,None)
                    exigir(row is not None and len(row)==5 and
                           row[:4]==["ITEM",str(l),str(k),str(r)],("identidade",l,k,r))
                    v=tuple(map(int,row[4].split(",")))
                    exigir(rank_inverso(l,k,v)==r,("rank inverso",l,k,r))
                    amostras+=1
            exigir(next(rows,None)==["REJEICOES",str(l),str(k),"3"],("rejeições",l,k))
        invalidos=[(251,3),(5779,47),(5781,47),(252,2),(252,48),(370,3),
                   (-1,3),(252,-1),(2147483647,47),(252,2147483647)]
        for l,k in invalidos:
            exigir(next(rows,None)==["INVALIDO",str(l),str(k)],("inválido",l,k))
        exigir(next(rows,None)==["RESUMO","228","90","138","7047",str(amostras),"10","684",str(pico)],"resumo")
        exigir(next(rows,None) is None,"linhas adicionais")
    exigir((pequenos,grandes,itens)==(90,138,7047),"totais")
    exigir(cardinalidade(279,3)==4186 and cardinalidade(280,3)==4095,"limiar legado")
    exigir(cardinalidade(5778,47)==18424,"limite do ano")
    exigir(cardinalidade(3000,47)==88003541993000812045696274984690138927794465924381691059914859881723776043204069233708095150800,
           "testemunha de 95 dígitos")
    exigir(amostras==414+maiores64 and maiores64>0,"amostras de rank grande")
    print(f"PERFIS=228 PEQUENOS=90 GRANDES=138 ITENS={itens} AMOSTRAS={amostras} RANKS_ACIMA_UINT64={maiores64}")
    print(f"INVALIDOS=10 RANKS_RECUSADOS=684 PICO_CELULAS_DP={pico}")
    print("ETAPA47_PATCH23_DELIMITADO_PASS")

if __name__=="__main__":
    main()
