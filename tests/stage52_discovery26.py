#!/usr/bin/env python3
"""DISCOVERY26: puerta de apertura y recorrido histórico entre años."""
from pathlib import Path
import hashlib
import json
import os
import sys
import stage51_patch25 as p
import stage36_discovery18 as d
from stage36_discovery18 import q

BASE="1bb125a5d50d7ba6389dc38a9555043f2274b109"
PIN="9136d131f72cb43abebedbdda13aed4e10e53b5d"
FIX="artifacts/stage52-discovery26-expected-20261213.json"
PINS={**p.PINS,
      "tests/stage51_patch25.py":"3a3ec12f20af103f0fa35cc07a47c194769629b3",
      "tests/stage36_discovery18.py":"b1b7e3ef81197cbd48806732f574f7fdd767c459",
      "tests/stage02_b03_signed_year_oracle.py":"5e74848e5a121af6968c6bddf0989f66007b6fbb",
      d.FIX:"5b41926e97b77e067c116c1509c71087ad718c88",
      "artifacts/stage51-patch25-acceptance-20261213.md":"38fa68d2cabdc2a17ed58694fd639c6e690d5675"}
BACK="(br_if $backwardDone (i32.gt_s (call $w_cmp (local.get $tDay) (call $year_open_day (local.get $y))) (i32.const 0)))"
OLD=BACK.replace("i32.gt_s","i32.ge_s",1)

def matrix():
    years=d.registros()
    targets=set()
    for y in years:
        a,b=y[3:5]
        targets.update([a+1,a+2,(a+b)//2,b-1,b])
    for y in years[1:]:
        a=y[3]
        targets.update([a-1,a,a+1])
    rows=[]
    for t in sorted(targets):
        real,=[y for y in years if y[3]<t<=y[4]]
        # En la búsqueda anterior el empate detiene el retroceso.
        # En el avance el cierre del año anterior ya contiene el objetivo.
        legacy=next((y for y in years if y[0]==real[0]+1<=5000 and y[3]==t),real)
        rows.append(dict(t=t,real=real,legacy=legacy))
    data=dict(anios=years,objetivos=rows)
    assert data==json.loads((q.ROOT/FIX).read_bytes())
    assert len(rows)==45 and sum(r["real"]!=r["legacy"] for r in rows)==4
    return data

def prepare(source):
    assert source.count(BACK)==1 and OLD not in source
    assert "(call $ignoreJumpEstimate (local.get $y) (local.get $tDay))" in source
    data=matrix()
    functions=[]
    d.caminos(source,functions)
    assert len(functions)==2
    copy=functions[1]
    assert copy.count(BACK)==1 and copy.count("$qa18_camino")==1
    ghost=copy.replace("$qa18_camino","$qa26_legacy",1).replace(BACK,OLD,1)
    assert ghost.replace("$qa26_legacy","$qa18_camino",1).replace(OLD,BACK,1)==copy
    functions.append(ghost)
    expected={}
    for i,r in enumerate(data["objetivos"]):
        t=r["t"]
        label=f"puerta_{i:02}"
        body=["(local.set $c (call $w_from_i64 (i64.const -15055671)))",
              f"(local.set $t (call $w_from_i64 (i64.const {t})))"]
        values=[]
        def read(expr,x):
            k=(abs(x).bit_length()+29)//30
            body.extend([f"(local.set $p {expr})","(call $w_sign (local.get $p))","(call $w_len (local.get $p))"])
            body.extend(f"(call $w_limb (local.get $p) (i32.const {j}))" for j in range(k))
            values.extend([0xffffffff if x<0 else int(x>0),k]+[(abs(x)>>(30*j))%(2**30) for j in range(k)])
        for fn,key in [("qa26_legacy","legacy"),("qa18_camino","real")]:
            y=r[key]
            body.append(f"(local.set $y (call ${fn} (local.get $c) (local.get $t)))")
            for field,x in zip(["number","open_idx","close_idx","open_day","close_day"],y):
                read(f"(call $year_{field} (local.get $y))",x)
            body.extend(["(global.get $qa18_avance)","(global.get $qa18_retroceso)",
                         "(call $year_interval_contains (local.get $y) (local.get $t))"])
            values.extend([max(y[0]-5000,0),max(5000-y[0],0),int(y[3]<t<=y[4])])
        read("(local.get $t)",t)
        expected[label]=values
        functions.append(f'  (func (export "{label}") (result '+" ".join(["i32"]*len(values))+
                         ") (local $c i32) (local $t i32) (local $y i32) (local $p i32)\n    "+
                         "\n    ".join(body)+")")
    return q.overlay(source,functions),expected

def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    q.check(q.ROOT,q.SRC,PIN,BASE)
    raw=(q.ROOT/q.SRC).read_bytes()
    fixed=(q.ROOT/FIX).read_bytes()
    assert q.git("rev-parse","HEAD:"+FIX)==q.blob(fixed)
    wat,want=prepare(raw.decode())
    (out/"dut.wat").write_bytes(raw)
    (out/"sonda.wat").write_text(wat,encoding="utf-8")
    (out/"matriz26.json").write_bytes(fixed)
    (out/"esperado.json").write_text(json.dumps(want,indent=2)+"\n")
    for name in ("dut","sonda"):
        run("compilar-"+name,["wat2wasm",str(out/(name+".wat")),"-o",str(out/(name+".wasm"))])
        run("validar-"+name,["wasm-validate",str(out/(name+".wasm"))])
    for name,values in want.items():
        run(name,["wasmkit","run",str(out/"sonda.wasm"),name],values)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    rows=matrix()["objetivos"]
    dif=sum(r["real"]!=r["legacy"] for r in rows)
    summary=dict(etapa=52,head=os.environ["GITHUB_SHA"],base=BASE,blob=PIN,
                 sha256=hashlib.sha256(raw).hexdigest(),casos=len(rows),diferencias=dif,
                 coincidencias=len(rows)-dif,campos=5,fuentes=56,registros=56,
                 native="PASS",divergencia="RED_RECONSTRUIDO",aceptacion="PENDIENTE")
    (out/"resumen.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary),flush=True)

if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
