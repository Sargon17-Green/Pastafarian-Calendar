#!/usr/bin/env python3
"""Oráculo de auditoría para años con signo y cruces de la fundación."""
from pathlib import Path
import sys,signal,resource,time,json,hashlib
from stage55_oraculo import b,tejido,cerrar

def consulta(g,y,i,j,objetivo,c=0):
    # Las puertas usan la fundación. Las preguntas de estructura usan el día de cálculo.
    original=b.sauce
    if c:
        def salsa(_,t):
            return original(c,t)
        b.sauce=salsa
    try:
        a=b.year_structure(g,y,i,j)
    finally:
        b.sauce=original
    lo=a['open_day']
    assert lo<objetivo<=a['close_day']
    motor=tejido.suffix_unrank_by_month_subsets
    try:
        tejido.suffix_unrank_by_month_subsets=cerrar
        w=tejido.unrank_weave_at(a['month_lengths'],int(a['weave_rank']),objetivo-lo-1,full=True)
    finally:
        tejido.suffix_unrank_by_month_subsets=motor
    assert w['family_size']==a['weave_count']
    pos=objetivo-lo
    m=w['word'][pos-1]
    t=i
    for idx,ancho in enumerate(a['cutlet_partition']):
        inicio=g.get(t)+b.ANCHOR
        t+=ancho
        if inicio<objetivo<=b.ANCHOR+g.get(t):
            campos=[str(y),a['cutlet_names'][idx],objetivo-inicio,a['month_names'][m-1],w['word'][:pos].count(m)]
            break
    else: raise ValueError('Día sin chuleta')
    return dict(c=b.ANCHOR+c,t=objetivo,campos=campos,anio=[y,i,j,lo,a['close_day']],
                tejido=w['word'],particion=a['cutlet_partition'],chuletas=a['cutlet_names'],
                longitudes=a['month_lengths'],meses=a['month_names'])

def con_signo():
    g=b.Gates()
    i,j=b.foundation(g)
    pasos=[]
    for y in range(5000,-2,-1):
        a,z=g.get(i)+b.ANCHOR,g.get(j)+b.ANCHOR
        assert 252<=z-a<=5778 and 6<=j-i<=137
        if pasos:assert (j,z)==(pasos[-1][1],pasos[-1][3])
        pasos.append([y,i,j,a,z])
        if y>-1:i,j=b.neighbor(g,i,False),i
    assert len(pasos)==5002
    return dict(pasos=pasos,casos=[consulta(g,y,i,j,(a+z+1)//2) for y,i,j,a,z in pasos[-3:]])

def cercanas():
    g=b.Gates()
    i,j=b.foundation(g)
    # Garantizar que no se necesitan puertas nuevas en la selección de la estructura.
    for k in (-32,32):g.get(k)
    casos=[consulta(g,5000,i,j,b.ANCHOR+t) for t in [0,-1,1,g.get(1)]]
    for c in [-1,1]:
        opciones=sorted((g.get(v)-g.get(u),u,v) for u in range(-32,33) for v in range(u+6,33)
                        if g.get(u)<c<=g.get(v) and 252<=g.get(v)-g.get(u)<=5778)
        assert g.get(-32)<c-5778 and g.get(32)>c+5778
        original=b.sauce
        try:
            b.sauce=lambda _,t:original(c,t)
            _,u,v=opciones[b.select(c,1,10,len(opciones))-1]
        finally:
            b.sauce=original
        # El día de cálculo no coincide con una puerta en estos dos casos.
        assert c not in g.days.values()
        casos.append(consulta_sin_puerta(g,u,v,c))
    return dict(casos=casos)

def consulta_sin_puerta(g,u,v,c):
    # Reindexar las puertas fuera de cero para que el oráculo de la etapa 02
    # no imponga una frontera inexistente en el día de la fundación.
    class Traslado:
        def get(self,k):return g.get(k-100)
    x=consulta(Traslado(),5000,u+100,v+100,b.ANCHOR-c,c)
    x['anio'][1:3]=[u,v]
    return x

if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=3: raise SystemExit('Se requieren un grupo de consultas y una ruta de salida.')
    signal.alarm(120)
    resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,)*2)
    resource.setrlimit(resource.RLIMIT_CPU,(90,90))
    inicio=time.monotonic()
    datos={'signo':con_signo,'cercanas':cercanas}[sys.argv[1]]()
    salida=Path(sys.argv[2])
    contenido=(json.dumps(datos,separators=(',',':'))+'\n').encode()
    with salida.open('xb') as f:f.write(contenido)
    print(json.dumps(dict(sha256=hashlib.sha256(contenido).hexdigest(),casos=[[x['c'],x['t'],x['campos']] for x in datos['casos']],
                          segundos=time.monotonic()-inicio,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)))
