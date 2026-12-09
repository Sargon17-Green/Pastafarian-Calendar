"""Auditoria independente da descoberta 22, sem introduzir o remendo."""
import csv, math, sys

nomes = ["bronze", "raposa", "rim", "Lagash", "pensamento",
         "quatro partes de nove", "Palgurash", "junça", "aglomerado",
         "escorpião", "cinza", "trigo", "rio", "riso", "Acade",
         "chifre", "o boião vazio"]

def posicao_distinta(a):
    # Inversão da permutação: cálculo de posição, não unrank Pascal.
    restantes = list(range(1, 18))
    r = 1
    for i, x in enumerate(a):
        j = restantes.index(x)
        r += j * math.perm(16-i, len(a)-i-1)
        restantes.remove(x)
    return r

contagens = [0, 0, 0]
with open(sys.argv[1], encoding="utf-8", newline="") as arquivo:
    linhas = iter(csv.reader(arquivo, delimiter="\t"))
    for k in range(6,18):
        n = math.perm(17,k)
        ranks = [*range(1,513),n//2,n-1,n]
        if k==6:
            ranks.append(1+sum(d*17**i for i,d in enumerate([5,4,3,2,1,0])))
        for r in ranks:
            linha = next(linhas)
            assert len(linha)==5+3*k, linha
            kk,nn,rr,rep,igual=map(int,linha[:5])
            assert (kk,nn,rr)==(k,n,r)
            a=list(map(int,linha[5:5+k]))
            b=list(map(int,linha[5+k:5+2*k]))
            assert all(1<=x<=17 for x in a+b)
            assert sum((x-1)*17**i for i,x in enumerate(a))==r-1
            assert len(set(b))==k and posicao_distinta(b)==r
            assert linha[5+2*k:]==[nomes[x-1] for x in a]
            assert rep==int(len(set(a))<k) and igual==int(a==b)
            if igual: contagens[2]+=1
            elif rep: contagens[0]+=1
            else:
                assert posicao_distinta(a)!=r
                contagens[1]+=1
    assert next(linhas,None) is None
assert contagens==[6174,7,0],contagens
with open(sys.argv[2],encoding="utf-8") as arquivo:
    assert arquivo.read().splitlines()==[f"REJEICAO\t{i}" for i in range(1,8)]+["RESUMO\t6181\t6174\t7\t0"]
print("linhas=6181 repetidos=6174 distintos_errados=7 coincidentes=0 rejeicoes=7/7 inesperados=0")
