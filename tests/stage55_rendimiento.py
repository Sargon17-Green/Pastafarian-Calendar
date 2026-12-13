#!/usr/bin/env python3
"""Auditoría de la división entera para años con signo. No acepta por sí sola la etapa 55."""
from pathlib import Path
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
import stage54_integracion as anterior
from stage54_integracion import q,p,d,NEW,camino
from run_stage02_b06_boundary_qa import rss_bytes
BASE="f3ed99814eaaa55b6990b16d7b4925daa39c0309"
PIN="99beef71d31d35dc0d4d815f127496e5c4da4f0f"
PINS={**anterior.PINS,
      "tests/stage54_cierre.py":"c26778c307ad40abfcfc4b05e5745aa24a40a066",
      "tests/stage54_integracion.py":"ccec3ad68d57773b95f2e1979c0d22be5bf85ba9",
      "tests/stage55_oraculo.py":"35507d773da105a2060f436884676ed52706dc07",
      "tests/stage55_limite.mjs":"af81d0151344dbb75837788d238bf61988be46df",
      "artifacts/stage54-integracion-aceptacion-20261213.md":"79b95e3e7e72e6c39ea55d1d3fd6525ccf680247",
      "artifacts/stage55-limite-20261213.json":"6f02c3ecbdbe3d6ac5daa74bc618cf4e3e781056",
}

def bajo_limite(out,modo,wasm):
    cmd=["node","--max-old-space-size=256","tests/stage55_control.mjs",str(wasm),modo,str(out/"referencia.json")]
    t=time.monotonic()
    pico=0
    with (out/(modo+".json")).open("w") as so,(out/(modo+".stderr")).open("w") as se:
        proc=subprocess.Popen(cmd,stdout=so,stderr=se,start_new_session=True)
        while proc.poll() is None:
            pico=max(pico,rss_bytes(proc.pid) or 0)
            if pico>1024**3 or time.monotonic()-t>180:
                try: os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                break
            time.sleep(.05)
        rc=proc.wait(timeout=5)
    recibo=dict(modo=modo,segundos=time.monotonic()-t,pico=pico,salida=rc)
    (out/(modo+"-recibo.json")).write_text(json.dumps(recibo)+"\n")
    print(json.dumps(recibo),flush=True)
    assert rc==0 and pico<=1024**3 and recibo["segundos"]<=180
    assert not (out/(modo+".stderr")).stat().st_size
    respuesta=json.loads((out/(modo+".json")).read_text())
    assert respuesta["sha256"]==hashlib.sha256(wasm.read_bytes()).hexdigest()
    return respuesta

def comprobar_largo(out,raw,run):
    destino=out/"distancia"
    destino.mkdir()
    subprocess.run([sys.executable,"-B","tests/stage55_oraculo.py","-16655671",str(destino/"referencia.json")],
                   check=True,timeout=125)
    ref=json.loads((destino/"referencia.json").read_text())
    assert len(ref["registros"])==379 and ref["campos"]==["4622",8,220,14,19]
    motor=raw.decode()
    marca="    (call $metrica (i32.const 34088))"
    assert motor.count(marca)==1
    # Cada entero residente tiene capacidad para cinco miembros: 12 + 5*4.
    copia="""    (if (i32.ge_u (i32.load (i32.const 34088)) (i32.const 379)) (then unreachable))
"""
    for j in range(5):
        copia+=f"""    (memory.copy (i32.add (i32.const {47000000+32*j}) (i32.mul (i32.load (i32.const 34088)) (i32.const 160)))
      (i32.load offset={4*j} (local.get $destino)) (i32.const 32))
"""
    instrumentado=motor.replace(marca,copia+marca)
    assert instrumentado.replace(copia,"",1)==motor and 47000000+379*160<48000000
    extra=['  (export "iniciar" (func $init_m))','  (export "antes" (func $divisionAnterior))',
           '  (export "ahora" (func $divmod))']
    wat=destino/"control.wat"
    wat.write_text(q.overlay(instrumentado,extra))
    wasm=destino/"control.wasm"
    run("compilar-control",["wat2wasm",str(wat),"-o",str(wasm)])
    run("validar-control",["wasm-validate",str(wasm)])
    aritmetica=bajo_limite(destino,"division",wasm)
    assert aritmetica["divisiones"]>=1024
    exacto=bajo_limite(destino,"publica",out/"publica/calendar_production.wasm")
    traza=bajo_limite(destino,"traza",wasm)
    assert traza["copia"]==ref["registros"] and traza["campos"]==exacto["campos"]==ref["campos"]
    assert exacto["registros"]==379 and traza["salsas"]==exacto["salsas"]

def main(out):
    from stage55_division import casos,palabras,M
    hist=[0,0,0]
    for n in casos():
        q0,r0,k=palabras(n)
        assert (q0,r0)==divmod(n,M)
        hist[k]+=1
    assert min(hist)>0
    print(hist,flush=True)
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    old=subprocess.check_output(["git","show",BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    raw=(q.ROOT/q.SRC).read_bytes()
    assert q.blob(old)=="f9bee89bbc6489ecca42530d19f81dc62109865e" and raw!=old
    assert q.git("rev-parse",BASE+":"+q.SRC)=="f9bee89bbc6489ecca42530d19f81dc62109865e"
    assert q.git("rev-parse","HEAD:"+q.SRC)==q.blob(raw)==PIN
    (out/"correcciones.json").write_text(json.dumps(hist)+"\n")
    (out/"camino.json").write_text(json.dumps(camino(raw.decode()),indent=2)+"\n")
    # La interfaz pública se ensaya en un proceso independiente con sus límites históricos.
    publica=out/"publica"
    subprocess.run([sys.executable,"-B","tests/stage54_cierre.py",str(publica)],
                   check=True,cwd=q.ROOT,timeout=405)
    recibo=json.loads((publica/"native-receipt.json").read_text())
    assert recibo["sha"]==os.environ["GITHUB_SHA"] and recibo["exit"]==0
    assert json.loads((publica/"build.json").read_text())["wat_sha256"]==hashlib.sha256(raw).hexdigest()
    assert not recibo["timed_out"] and not recibo["over_limit"]
    assert recibo["peak_sampled_rss_bytes"]<=1024**3
    assert json.loads((publica/"enumeracion.json").read_text())==dict(palabras=140,diferencias_subconjuntos=98)
    assert len((publica/"native.stdout.jsonl").read_text().splitlines())==6
    comprobar_largo(out,raw,run)
    fixed=(q.ROOT/d.FIX).read_bytes()
    # Se conserva el arnés anterior sin alterar su anclaje de origen.
    previous=d.BACK
    try:
        d.BACK=NEW
        wat,want=d.prepare(raw.decode())
    finally:
        d.BACK=previous
    (out/"base.wat").write_bytes(old)
    (out/"dut.wat").write_bytes(raw)
    (out/"sonda.wat").write_text(wat,encoding="utf-8")
    (out/"matriz26.json").write_bytes(fixed)
    (out/"esperado.json").write_text(json.dumps(want,indent=2)+"\n")
    for name in ("dut","sonda"):
        run("compilar-"+name,["wat2wasm",str(out/(name+".wat")),"-o",str(out/(name+".wasm"))])
        run("validar-"+name,["wasm-validate",str(out/(name+".wasm"))])
    for name,values in want.items():
        run(name,["wasmkit","run",str(out/"sonda.wasm"),name],values)
    # Repetir regresiones solo porque cambió el blob del motor.
    reg=out/"parche25"
    reg.mkdir()
    run.__globals__["OUT"]=reg
    pre25=subprocess.check_output(["git","show",p.BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    f25=(q.ROOT/p.d.FIX).read_bytes()
    fixtures=json.loads(f25)
    normal,traced,expected=p.prepare(pre25.decode(),raw.decode(),fixtures)
    (reg/"matriz25.json").write_bytes(f25)
    (reg/"esperado.json").write_text(json.dumps(expected,indent=2)+"\n")
    for name,text in [("sonda",normal),("traza",traced)]:
        (reg/(name+".wat")).write_text(text,encoding="utf-8")
        run("compilar-"+name,["wat2wasm",str(reg/(name+".wat")),"-o",str(reg/(name+".wasm"))])
        run("validar-"+name,["wasm-validate",str(reg/(name+".wasm"))])
    for name,values in expected.items():
        run(name,["wasmkit","run",str(reg/"sonda.wasm"),name],values)
        run("traza_"+name,["wasmkit","run",str(reg/"traza.wasm"),name],values)
    reg24=out/"regresion24"
    reg24.mkdir()
    run.__globals__["OUT"]=reg24
    previous=p.d.p.d.probe(reg24,raw,False,run)
    p.d.p.regress(reg24,raw.decode(),run)
    run.__globals__["OUT"]=out
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    rows=d.matrix()["objetivos"]
    summary=dict(etapa=55,consultas_publicas=5,head=os.environ["GITHUB_SHA"],base=BASE,blob=PIN,
                 sha256=hashlib.sha256(raw).hexdigest(),casos=len(rows),
                 divergencias_reconstruidas=sum(r["real"]!=r["legacy"] for r in rows),
                 campos=5,fuentes=56,registros=56,objetivos25=sum(len(f["expected"]) for f in fixtures),
                 grupos25=len(expected),regresion24=previous,native="PASS",aceptacion="PENDIENTE")
    (out/"resumen.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary),flush=True)

if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
