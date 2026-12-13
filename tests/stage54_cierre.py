#!/usr/bin/env python3
"""Oráculo independiente para el cierre cronológico de la etapa 54."""
import json
from itertools import product
from pathlib import Path
import sys
import stage02_calendar_weave_independent_oracle as tejido

def cerrar(remaining, first, one_based_rank):
    """Contar bloques acumulados por el último símbolo permitido, de mayor a menor."""
    c=list(remaining)
    n=sum(c)
    r=one_based_rank
    familia=tejido.completion_factor(c,first,len(c))
    assert 1<=r<=familia and all(x>0 for x in c[first:]) and not any(c[:first])
    salida=[]
    while n:
        # El último lugar de los primeros j+1 meses está reservado a j.
        # Entre los otros S-1 lugares, S-c[j] pertenecen a meses menores.
        # Por simetría de la elección de posiciones, esa misma fracción de
        # palabras empieza por un mes menor. Los cierres siguen ordenados.
        j=len(c)-1
        bloque=familia
        s=n
        while j>first:
            menores,resto=divmod(bloque*(s-c[j]),s-1)
            assert resto==0
            if r>menores:
                r-=menores
                bloque-=menores
                break
            bloque=menores
            s-=c[j]
            j-=1
        assert 1<=r<=bloque and c[j]>0
        salida.append(j+1)
        familia=bloque
        c[j]-=1
        n-=1
        if not c[j]:
            assert j==first
            first+=1
    assert r==familia==1 and first==len(c)
    return salida

def verificar():
    # Enumeración directa de palabras, sin recuento dinámico ni rangos del motor.
    total=distintas=0
    for c in ([1],[2,1],[2,2,2],[2,3,2],[3,2,2],[2,2,2,1],[1,2,2,2]):
        m=len(c)
        k=0
        for w in product(range(1,m+1),repeat=sum(c)):
            if any(w.count(i+1)!=x for i,x in enumerate(c)):
                continue
            if any(w[::-1].index(i)<w[::-1].index(i+1) for i in range(1,m)):
                continue
            k+=1
            assert cerrar(c,0,k)==list(w)
            distintas+=tejido.suffix_unrank_by_month_subsets(c,0,k)!=list(w)
        assert k==tejido.completion_factor(c,0,m)
        total+=k
    assert distintas>0
    return dict(palabras=total,diferencias_subconjuntos=distintas)

def main():
    import run_stage02_production_entrypoint as protocolo
    out=Path(sys.argv[1])
    out.mkdir(parents=True,exist_ok=False)
    (out/"enumeracion.json").write_text(json.dumps(verificar())+"\n")
    # Un proceso separado conserva todos los límites y aserciones de la batería.
    # Solo cambia la enumeración del sufijo. Ningún valor proviene del motor.
    original=tejido.suffix_unrank_by_month_subsets
    assert protocolo.base.weave is tejido
    try:
        tejido.suffix_unrank_by_month_subsets=cerrar
        protocolo.main()
    finally:
        tejido.suffix_unrank_by_month_subsets=original

if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main()
