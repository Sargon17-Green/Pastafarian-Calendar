#!/usr/bin/env python3
"""Oráculo direto em inteiros Python, sem atualização incremental do anel."""
import csv
import sys
from collections import Counter
from pathlib import Path

M=2**127-1
PERFIS=[[6,123,123],[84]*3,[123,123,6],[123]*3,[4,4,122,122],
        [63]*4,[68]+[4]*46,[120]+[123]*46,[64]*39+[63]*8,[100]*10,[122]*3]

def exigir(ok,msg):
    if not ok:
        raise AssertionError(msg)

def ghost(lengths,first,step):
    remaining=list(lengths)
    k=len(lengths)
    out=[]
    for d in range(sum(lengths)):
        start=(first-1+step*d)%M%k
        for shift in range(k):
            j=(start+shift)%k
            if remaining[j]:
                remaining[j]-=1
                out.append(j+1)
                break
        else:
            raise AssertionError("nenhum restante")
    exigir(not any(remaining),"restantes")
    return out

def legalidade(v,k):
    primeiras=[v.index(j) for j in range(1,k+1)]
    ultimas=[len(v)-1-v[::-1].index(j) for j in range(1,k+1)]
    return primeiras==sorted(primeiras),ultimas==sorted(ultimas)

def main():
    classes=Counter()
    dias=0
    with Path(sys.argv[1]).open(encoding="utf-8",newline="") as f:
        rows=csv.reader(f,delimiter="\t")
        for ident,lengths in enumerate(PERFIS,1):
            k=len(lengths)
            exigir(252<=sum(lengths)<=5778 and 3<=k<=47 and
                    all(4<=x<=123 for x in lengths),"perfil")
            for first in (1,2,k,2**64+1,M-1,M):
                for step in (-1,1):
                    g=ghost(lengths,first,step)
                    exigir(Counter(g)==Counter(dict(enumerate(lengths,1))),"multiplicidades")
                    a,b=legalidade(g,k)
                    expected=["CASO",str(ident),",".join(map(str,lengths)),str(first),str(step),
                              str(int(a)),str(int(b)),",".join(map(str,g))]
                    exigir(next(rows,None)==expected,("caso",ident,first,step))
                    classes[a,b]+=1
                    dias+=len(g)
        for i in range(1,14):
            exigir(next(rows,None)==["INVALIDO",str(i)],("inválido",i))
        exigir(next(rows,None)==["RESUMO","132","144300","14","4","21","93","13"],"resumo")
        exigir(next(rows,None) is None,"linhas adicionais")
    exigir(dias==144300 and classes=={(True,True):14,(True,False):4,
            (False,True):21,(False,False):93},"classes")
    print("CASOS=132 DIAS=144300 MULTIPLICIDADES=132 LEGAL=14 SO_PRIMEIRA=4 SO_ULTIMA=21 NENHUMA=93 INVALIDOS=13")
    print("ETAPA48_DISCOVERY24_EXPECTED_RED_DELIMITADO_PASS")
if __name__=="__main__":
    main()
