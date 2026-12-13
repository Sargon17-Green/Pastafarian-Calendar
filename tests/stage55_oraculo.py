#!/usr/bin/env python3
"""Derivación ajena al motor. Preguntas desde la fundación, sin saltos de año."""
import json
import sys
import resource
import signal
import time
from pathlib import Path
import stage02_b06_boundary_oracle as b
from stage54_cierre import cerrar, tejido

def construir(objetivo):
    g=b.Gates()
    y=5000
    i,j=b.foundation(g)
    registros=[]
    while True:
        izq=b.ANCHOR+g.get(i)
        der=b.ANCHOR+g.get(j)
        assert 252<=der-izq<=5778 and j-i>=6
        registros.append([y,i,j,izq,der])
        if izq<objetivo<=der:
            break
        if objetivo<=izq:
            i,j=b.neighbor(g,i,False),i
            y-=1
        else:
            i,j=j,b.neighbor(g,j,True)
            y+=1
    estado=b.year_structure(g,y,i,j)
    original=tejido.suffix_unrank_by_month_subsets
    try:
        tejido.suffix_unrank_by_month_subsets=cerrar
        r=tejido.unrank_weave_at(estado['month_lengths'],int(estado['weave_rank']),objetivo-izq-1,full=True)
    finally:
        tejido.suffix_unrank_by_month_subsets=original
    assert r['family_size']==estado['weave_count']
    cursor=i
    for pos,paso in enumerate(estado['cutlet_partition']):
        primero=b.ANCHOR+g.get(cursor)
        cursor+=paso
        if primero<objetivo<=b.ANCHOR+g.get(cursor):
            campos=[str(y),estado['cutlet_names'][pos],objetivo-primero,
                    estado['month_names'][r['month_id']-1],r['day_in_month']]
            break
    else:
        raise AssertionError('Ninguna chuleta contiene el objetivo.')
    return dict(c=b.ANCHOR,t=objetivo,campos=campos,registros=registros,tejido=r['word'])

if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=3:
        raise SystemExit('Indicar día y archivo de salida.')
    signal.alarm(120)
    resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,)*2)
    resource.setrlimit(resource.RLIMIT_CPU,(90,90))
    inicio=time.monotonic()
    datos=construir(int(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(datos)+'\n')
    print(json.dumps(dict(campos=datos['campos'],registros=len(datos['registros']),
                          segundos=time.monotonic()-inicio,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)))
