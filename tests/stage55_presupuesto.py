#!/usr/bin/env python3
"""Ejecutar una consulta con tiempo y RSS vigilados, sin divulgar resultados parciales."""
import hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
if not __debug__ or len(sys.argv)!=5:raise SystemExit('Se requieren WASM, referencias, año y carpeta de salida.')
archivo,referencias=map(Path,sys.argv[1:3])
anio=sys.argv[3]
assert anio in ('1','0','-1')
salida=Path(sys.argv[4])
salida.mkdir(parents=True,exist_ok=False)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
cmd=['node','--max-old-space-size=256','tests/stage55_consultas.mjs',str(archivo),str(referencias),anio]
inicio=time.monotonic()
pico=0
causa=None
with (salida/'salida.json').open('wb') as so,(salida/'errores.txt').open('wb') as se:
    p=subprocess.Popen(cmd,stdout=so,stderr=se,start_new_session=True)
    while p.poll() is None:
        try:pico=max(pico,int(Path(f'/proc/{p.pid}/statm').read_text().split()[1])*os.sysconf('SC_PAGE_SIZE'))
        except (IndexError,FileNotFoundError,ProcessLookupError):pass
        if pico>2**30 or time.monotonic()-inicio>=180:
            causa='memoria' if pico>2**30 else 'tiempo'
            try:os.killpg(p.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            break
        time.sleep(.04)
    rc=p.wait(timeout=5)
tiempo=time.monotonic()-inicio
if tiempo>180 and not causa:causa='tiempo'
datos=dict(anio=anio,sha256=sha(archivo),referencia=sha(referencias),node=subprocess.check_output(['node','--version'],text=True).strip(),
           segundos=tiempo,pico=pico,limite_s=180,limite_rss=2**30,causa=causa,salida=rc,bytes=(salida/'salida.json').stat().st_size)
(salida/'recibo.json').write_text(json.dumps(datos)+'\n')
print(json.dumps(datos))
if causa:raise SystemExit(124)
assert rc==0 and 0<pico<=2**30
r=json.loads((salida/'salida.json').read_text())
assert r['sha256']==datos['sha256'] and r['referencia']==datos['referencia'] and r['respuestas'][0]['campos'][0]==anio
