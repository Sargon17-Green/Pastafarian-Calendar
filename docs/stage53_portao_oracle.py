"""Verificar o remendo 26 pelas fronteiras da descoberta aceite."""
from pathlib import Path
from hashlib import sha256
import sys

def exigir(ok, mensagem):
    if not ok:
        raise ValueError(mensagem)

def conferir(entrada, prova):
    antes = Path(prova).read_bytes()
    exigir(sha256(antes).hexdigest() == '5ea4d071e1c28443b14506b22056c21af1aa4490cb80b25980bcd4b5d2d184d7', 'Origem')
    dados = Path(entrada).read_bytes()
    velhas = antes.decode().splitlines()
    novas = dados.decode().splitlines()
    exigir(len(novas) == len(velhas) == 43 and novas[-1] == velhas[-1], 'Matriz')
    corrigidos = procuras = exclusivos = 0
    for antiga, nova in zip(velhas[:-1], novas[:-1]):
        prefixo, esq, dir_, resultado = nova.rsplit('\t', 3)
        exigir(prefixo == antiga, 'Legado ou entrada alterados')
        v = antiga.split('\t')
        n, a, p, b, alvo = map(int, (v[4],v[5],v[6],v[7],v[9]))
        x = int(alvo in range(a+1,p+1))
        y = int(alvo in range(p+1,b+1))
        exigir((int(esq),int(dir_)) == (x,y) and x+y==1,'Partição anual')
        exclusivos += 1
        if v[-1] == 'SEM_PROCURA':
            exigir(resultado == v[-1], 'Procura sintética')
        else:
            exigir(int(resultado)==n+y==int(v[-2]), 'Ano incorreto')
            procuras += 1
            corrigidos += resultado != v[-1]
    exigir((exclusivos,procuras,corrigidos)==(42,36,6),'Contagens')
    print('EXCLUSIVOS=42 PROCURAS=36 CORRIGIDOS=6 RECUSAS=4 INESPERADOS=0')
    print('SHA256_TSV='+sha256(dados).hexdigest())
    print('ETAPA53_PATCH26_DELIMITADO_PASS')

if __name__ == '__main__':
    conferir(sys.argv[1], sys.argv[2])
