"""Classificar a fronteira pelo ordinal do dia desde o início de cada ano."""
from pathlib import Path
from hashlib import sha256
import sys

F = -15055671

def exigir(ok, msg):
    if not ok:
        raise AssertionError(msg)

def verificar(caminho):
    dados = Path(caminho).read_bytes()
    linhas = iter(dados.decode('utf8').splitlines())
    duplas = erros = total = 0
    anos = {}
    for ident in range(1, 6):
        real = ident <= 3
        for ordem in (range(-2, 2) if real else [0]):
            for delta in (-1, 0, 1):
                tag, i, o, c, ano, a, p, b, d, alvo, e, r, esperado, obtido = next(linhas).split('\t')
                exigir(tag == 'LIMITE' and (int(i),int(o),int(d)) == (ident,ordem,delta), 'Ordem')
                c,ano,a,p,b,alvo,e,r,esperado = map(int,(c,ano,a,p,b,alvo,e,r,esperado))
                exigir((c,ano) == ((F+ident-2,5000+ordem) if real else (0,ident-5)), 'Âncora')
                exigir(252 <= p-a <= 5778 and 252 <= b-p <= 5778 and alvo == p+delta, 'Dias')
                if not real:
                    exigir(p == (10**50+1)*(1 if ident==5 else -1) and (p-a,b-p)==(252,5778), 'Extremos')
                for numero,x,y in [(ano,a,p),(ano+1,p,b)]:
                    exigir(anos.setdefault((ident,numero),(x,y)) == (x,y), 'Fronteira instável')
                    if real and numero==5000:
                        exigir(c in range(x+1,y+1), 'Dia de cálculo')
                        if c==F:
                            exigir((x,y)==(-15057703,-15053459), 'Testemunha da etapa 38')
                exigir((e,r)==(int(alvo in range(a,p+1)),int(alvo in range(p,b+1))), 'Legado')
                unicos = [n for n,x,y in [(ano,a,p),(ano+1,p,b)] if alvo in range(x+1,y+1)]
                exigir(unicos == [esperado], 'Intervalo normativo')
                duplas += e*r
                if real:
                    antigo = min([z for z,aceita in ((ano,e),(ano+1,r)) if aceita],
                                 key=lambda z: abs(z-5000))
                    exigir(int(obtido)==antigo, 'Primeiro ano encontrado')
                    erros += antigo != esperado
                else:
                    exigir(obtido=='SEM_PROCURA', 'Procura sintética indevida')
                total += 1
    exigir((total,duplas,erros,len(anos))==(42,14,6,19),'Contraste')
    exigir(next(linhas)=='RESUMO\t42\t14\t6\t4' and next(linhas,None) is None,'Resumo')
    print('DIAS=42 DUPLAS=14 PROCURAS=36 ERROS_PREVISTOS=6 RECUSAS=4')
    print('SHA256_TSV='+sha256(dados).hexdigest())
    print('ETAPA52_DISCOVERY26_EXPECTED_RED_DELIMITADO_PASS')

if __name__ == '__main__':
    verificar(sys.argv[1])
