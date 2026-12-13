#!/usr/bin/env python3
"""Pruebas separadas de fiabilidad sobre el módulo de producción y su copia de observación."""
from pathlib import Path
import hashlib,json,os,signal,subprocess,sys,time
from stage55_sonda import preparar,a
BASE="f3ed99814eaaa55b6990b16d7b4925daa39c0309"
PIN="99beef71d31d35dc0d4d815f127496e5c4da4f0f"
PINS={**a.PINS,"tests/stage55_auditoria.py":"cdd59312dba90071190377fd79b3addf6752e849","src/source_language_catalog.wat":"736d4359e56273c985728096e35d21ee289ab9c8",
      "catalog/source_language_catalog.tsv":"cc03345cd5786fde57badece1f943e90b8a0db62",
      "CANONICAL_NAMES_LOCK.sha256":"449a5c7a6fa0b5ac4b227962eed39122bfca9e38"}

def ensayar(out,nombre,args):
    inicio=time.monotonic()
    pico=0
    with (out/(nombre+".json")).open("w") as so,(out/(nombre+".stderr")).open("w") as se:
        proc=subprocess.Popen(["node","--max-old-space-size=256",*args],stdout=so,stderr=se,start_new_session=True)
        while proc.poll() is None:
            pico=max(pico,a.rss_bytes(proc.pid) or 0)
            if time.monotonic()-inicio>180 or pico>2**30:
                try:os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                break
            time.sleep(.05)
        rc=proc.wait(timeout=5)
    recibo=dict(modo=nombre,segundos=time.monotonic()-inicio,pico=pico,salida=rc)
    (out/(nombre+"-recibo.json")).write_text(json.dumps(recibo)+"\n")
    print(json.dumps(recibo),flush=True)
    assert rc==0 and 0<pico<=2**30 and recibo["segundos"]<=180
    assert not (out/(nombre+".stderr")).stat().st_size
    return json.loads((out/(nombre+".json")).read_text())

def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for p,h in PINS.items():a.q.check(a.q.ROOT,p,h,BASE)
    run=a.q.locks(out,BASE)
    raw=Path(a.q.SRC).read_bytes()
    assert a.q.blob(raw)==PIN==a.q.git("rev-parse","HEAD:"+a.q.SRC)
    assert a.q.git("rev-parse",BASE+":"+a.q.SRC)==a.PIN
    for k,contenido in [('publica',raw),('observacion',preparar(raw.decode()).encode()),
                        ('catalogo',Path('src/source_language_catalog.wat').read_bytes())]:
        (out/(k+'.wat')).write_bytes(contenido)
        cmd=["wat2wasm","--debug-names",str(out/(k+'.wat')),"-o",str(out/(k+'.wasm'))]
        run("compilar-"+k,cmd)
        run("validar-"+k,["wasm-validate",str(out/(k+'.wasm'))])
    ref=out/'referencia.json'
    subprocess.run([sys.executable,"-B","tests/stage55_fechas.py","cercanas",str(ref)],timeout=125,check=True)
    assert hashlib.sha256(ref.read_bytes()).hexdigest()=="15e38cb709e256589c41781b8bef308f2057f39438632e7fbb237c19dcfd7d68"
    for m,k in [('cercanas','publica'),('alternadas','publica'),('fiabilidad','observacion')]:
        wasm=out/(k+'.wasm')
        x=ensayar(out,m,['tests/stage55_consultas.mjs',str(wasm),str(ref),m])
        assert x["sha256"]==hashlib.sha256(wasm.read_bytes()).hexdigest() and x["modo"]==m
        res=x["respuestas"]
        if m=='cercanas':
            assert len(res)==6
            originales=res
        if m=='alternadas':
            assert len(res)==2
            for r,s in zip(res,originales[5:3:-1]):
                assert {k:v for k,v in r.items() if k!='ms'}=={k:v for k,v in s.items() if k!='ms'}
        if m=='fiabilidad':
            assert len(res)==11 and sum(bool(r.get('error')) for r in res)==4
            assert all(r['campos']==originales[0]['campos'] and r['tejido']==originales[0]['tejido'] for r in res[:7])
    catalogo=ensayar(out,'nombres',['tests/stage55_catalogo.mjs',str(out/'catalogo.wasm'),str(out/'cercanas.json')])
    assert [r["n"] for r in catalogo]==[17,47] and not a.q.git('status','--porcelain')
    import stage55_rendimiento as bateria
    bateria.main(out/'regresiones')
    assert (out/'publica.wasm').read_bytes()==(out/'regresiones/publica/calendar_production.wasm').read_bytes()
    resumen=dict(sha=os.environ['GITHUB_SHA'],blob=PIN,consultas=6,alternadas=2,pruebas=11,nombres=64,aceptacion='PENDIENTE')
    (out/'resumen.json').write_text(json.dumps(resumen)+'\n')
    print(json.dumps(resumen))

if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:raise SystemExit('Se requiere una carpeta nueva y aserciones activas.')
    main(Path(sys.argv[1]).resolve())
