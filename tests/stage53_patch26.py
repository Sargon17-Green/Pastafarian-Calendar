#!/usr/bin/env python3
"""PATCH26: límite literal <= en el retroceso, con regresiones retenidas."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import stage52_discovery26 as d
from stage52_discovery26 import p,q

BASE="232f001e163750922615a1d97936e0a70f492ba5"
PIN="2ae9af5d8b8ef6a934b2ffd1a130fdb5eb6bf677"
PINS={**d.PINS,
      "tests/stage52_discovery26.py":"a47aae5a5b69ceb50a1c96fdc1e5c34a7d90529b",
      d.FIX:"25c1d4f53c90b72a1f32295c979765d0afdfdc91",
      "artifacts/stage52-discovery26-acceptance-20261213.md":"d6ea5690f05a7a4860614af7579898bad1261721"}
NEW="(br_if $backwardDone (i32.eqz (i32.le_s (call $w_cmp (local.get $tDay) (call $year_open_day (local.get $y))) (i32.const 0))))"

def delta(raw):
    assert q.blob(raw)==d.PIN
    old=raw.decode()
    assert old.count(d.BACK)==1 and NEW not in old
    new=old.replace(d.BACK,NEW,1)
    assert new.replace(NEW,d.BACK,1)==old
    return new.encode()

def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    old=subprocess.check_output(["git","show",BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    raw=(q.ROOT/q.SRC).read_bytes()
    assert raw==delta(old) and q.git("rev-parse","HEAD:"+q.SRC)==q.blob(raw)==PIN
    fixed=(q.ROOT/d.FIX).read_bytes()
    # La sonda acepta el nuevo anclaje exacto, sin editar el arnés histórico.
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
    summary=dict(etapa=53,head=os.environ["GITHUB_SHA"],base=BASE,blob=PIN,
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
