#!/usr/bin/env python3
"""Oráculo independente: DP de janela e enumeração limitada, nunca Pascal."""
import csv
import sys
from pathlib import Path

LIMITE = 4096
MAX_ANO = 5778
MAX_BYTES = 2 * 1024**3

def exigir(ok, mensagem):
    if not ok:
        raise AssertionError(mensagem)

def matriz():
    r = [(l, k) for k in range(3, 48)
         for l in (252, 253, (252 + min(5778, 123*k))//2,
                   min(5778,123*k)-1, min(5778,123*k))]
    return r + [(279,3),(280,3),(3000,47)]

def contagens():
    # O coeficiente de x^L em (x^4 + ... + x^123)^K é calculado
    # por convolução com janela deslizante; não usa inclusão-exclusão.
    dp = [1] + [0]*MAX_ANO
    out = {}
    wanted = set(matriz())
    for k in range(1, 48):
        ndp = [0]*(MAX_ANO+1)
        janela = 0
        for l in range(MAX_ANO+1):
            if l >= 4:
                janela += dp[l-4]
            if l >= 124:
                janela -= dp[l-124]
            ndp[l] = janela
        dp = ndp
        for l, kk in wanted:
            if kk == k:
                out[l,k] = dp[l]
    return out

def enumerar(l, k):
    if k == 0:
        if l == 0:
            yield ()
        return
    for x in range(4,124):
        if 4*(k-1) <= l-x <= 123*(k-1):
            for suffix in enumerar(l-x,k-1):
                yield (x,)+suffix

def main():
    path=Path(sys.argv[1])
    c=contagens()
    cases=matriz()
    exigir(len(cases)==len(set(cases))==228, "matriz")
    pequenos=recusas=itens=grandes=0
    with path.open(encoding="utf-8",newline="") as f:
        rows=csv.reader(f,delimiter="\t")
        for l,k in cases:
            n=c[l,k]
            bytes_min=n*k*4
            status="MATERIALIZADA" if n<=LIMITE else "RECUSADA"
            alocadas=n if n<=LIMITE else 0
            expected=["PERFIL",str(l),str(k),str(n),str(bytes_min),status,str(alocadas)]
            exigir(next(rows,None)==expected, ("perfil",l,k))
            if bytes_min>MAX_BYTES:
                grandes+=1
            if n<=LIMITE:
                pequenos+=1
                count=0
                for rank, value in enumerate(enumerar(l,k),1):
                    exigir(rank<=LIMITE, ("limite",l,k))
                    exigir(next(rows,None)==["ITEM",str(l),str(k),str(rank),
                           ",".join(map(str,value))], ("item",l,k,rank))
                    count+=1
                exigir(count==n, ("enumeração",l,k))
                itens+=count
            else:
                recusas+=1
        invalidos=[(251,3),(5779,47),(5781,47),(252,2),(252,48),
                   (370,3),(-1,3),(252,-1),(2147483647,47),(252,2147483647)]
        for l,k in invalidos:
            exigir(next(rows,None)==["INVALIDO",str(l),str(k),"CONTAGEM_RECUSADA",
                    "LISTA_RECUSADA","0"], ("inválido",l,k))
        exigir(next(rows,None)==["RESUMO","228","90","138","7047","10"], "resumo")
        exigir(next(rows,None) is None,"linhas adicionais")
    exigir((pequenos,recusas,itens,grandes)==(90,138,7047,127),"totais")
    exigir(c[279,3]==4186 and c[280,3]==4095,"fronteira")
    exigir(c[5778,47]==18424,"limite de 5778")
    enorme=c[3000,47]
    exigir(enorme==88003541993000812045696274984690138927794465924381691059914859881723776043204069233708095150800,
            "testemunha grande")
    print("PERFIS_EXATOS=228 MATERIALIZADAS=90 RECUSADAS_SEM_LINHAS=138 ITENS_EXATOS=7047 INVALIDOS=10")
    print("PERFIS_BYTES_MINIMOS_ACIMA_2GIB=127")
    print("TESTEMUNHA_3000_47_CARDINALIDADE="+str(enorme))
    print("TESTEMUNHA_3000_47_BYTES_MINIMOS="+str(enorme*47*4))
    print("ETAPA46_DISCOVERY23_EXPECTED_RED_DELIMITADO_PASS")

if __name__=="__main__":
    main()
