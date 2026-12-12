#!/usr/bin/env python3
"""DISCOVERY20. Contrastar el objetivo original con el primer día del año para el sello 20."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage39_patch19 as p
from stage39_patch19 import q

BASE="0b9205a0b0741b26c5e14ab58d73dd04c997e02e"
PIN="bb7a4297c27c87fe704172c48a01ec296c01d3f5"
PINS={**p.PINS,
      "tests/stage39_patch19.py":"cb5746b853b5bc6dee60ed3519c0248f48844ff4",
      "artifacts/stage39-patch19-acceptance-20261212.md":"fc9ea44983da8b9165d8fbe484d8b66b61ea3678"}
FIX="artifacts/stage40-discovery20-expected-20261212.json"
import stage20_discovery10 as words
import stage36_discovery18 as walk
import stage02_b03_signed_year_oracle as ref
LEGACY="""  (func $oldStructureSauce (param $cDay i32) (param $originalTargetDay i32)
    (call $sauce_wide (local.get $cDay) (local.get $originalTargetDay)))
"""


def summary():
    rows=matrix()
    return dict(objetivos=len(rows),salsas_distintas=sum(a!=b for _,_,a,b in rows),
                cuentas_distintas=sum(a[-1]!=b[-1] for _,_,a,b in rows))


def prepare(source,old):
    rows=matrix()
    assert rows==json.loads((q.ROOT/FIX).read_bytes())
    functions=[LEGACY] if old else []
    expected={}
    builder=source.split("  (func $build_year_structure_wide",1)[1].split("    ;; Número de chuletas",1)[0]
    if old:
        current=builder[builder.index("    (local.set $firstDay "):].strip()
        assert current.count("call $sauce_wide ")==1 and "(local.get $firstDay)" in current
    else:
        assert LEGACY in source
        current="(call $structureSaucePatch (local.get $cDay) (local.get $originalTargetDay) (local.get $year))"
        assert builder.count(current)==1
    for i,(record,target,legacy,right) in enumerate(rows):
        year,oi,ci,a,b=record
        name=f"salsa_{i:02}"
        def w(x):return f"(call $w_from_i64 (i64.const {x}))"
        body=["(call $s_init_constants)",f"(local.set $cDay {w(ref.ANCHOR)})",
              f"(local.set $originalTargetDay {w(target)})",
              "(local.set $year (call $year_new "+" ".join(w(x) for x in record)+"))",
              "(local.set $mark (global.get $W_HEAP))"]
        values=[]
        def observe(state):
            bowls,order,first,step,k=state
            for j,v in enumerate(bowls,1):
                body.extend(words.read(f"(call $bowl (i32.const {j}))"))
                values.extend(words.words(v))
            body.extend(f"(i32.load offset={4*j} (global.get $ORDER46))" for j in range(6))
            values.extend(order)
            body.append("(call $ask (i32.const 2) (i32.const 20) (global.get $TMP4))")
            body.extend(words.read("(global.get $TMP4)"))
            values.extend([step&0xffffffff]+words.words(first))
            body.extend([f"(call $s_from_u64 (global.get $s_N) (i64.const {min(17,ci-oi)-5}))",
                         "(call $s_select_family (i32.const 2) (i32.const 20) (global.get $s_N) (global.get $s_RESULT))",
                         "(i32.add (i32.const 5) (call $s_rank_small (global.get $s_RESULT)))"])
            values.append(k)
        if old:
            body.append("(call $oldStructureSauce (local.get $cDay) (local.get $originalTargetDay))")
            observe(legacy)
        body.append(current)
        observe(right)
        for ptr,x in [("(local.get $cDay)",ref.ANCHOR),("(local.get $originalTargetDay)",target),
                      ("(call $year_open_day (local.get $year))",a),("(call $year_close_day (local.get $year))",b)]:
            body.append(f"(i32.eqz (call $w_cmp {ptr} {w(x)}))")
            values.append(1)
        body+=["(global.set $W_HEAP (local.get $mark))","(global.get $production_state)"]
        values.append(0)
        expected[name]=values
        functions.append(f'  (func (export "{name}") (result '+" ".join(["i32"]*len(values))+
                         ") (local $cDay i32) (local $originalTargetDay i32) (local $year i32)"+
                         " (local $firstDay i32) (local $mark i32)\n    "+"\n    ".join(body)+")")
    return q.overlay(source,functions),expected



def matrix():
    # El oráculo B03 trabaja con coordenadas relativas a la Fundación.
    # Su función select está especializada en la vasija 1. Para el sello 20
    # se necesita la vasija 2 y su sucesora en el orden de la gota 46.
    def salsa(dia,opciones):
        cuencos,orden0=ref.sauce(0,dia-ref.ANCHOR)
        orden=[i+1 for i in orden0]
        assert sorted(orden)==list(range(1,7))
        assert len(cuencos)==6 and all(1<=x<=ref.M for x in cuencos)
        sello=20
        siguiente=orden[(orden.index(2)+1)%6]
        primera=ref.keep((cuencos[1]+sello+181)**2+179*cuencos[siguiente-1]+sello)
        segunda=ref.keep((primera+sello+194)**2+193*primera+197*cuencos[5])
        sentido=1 if segunda%2 else -1
        limite=ref.M//opciones*opciones
        admitida=primera if primera<=limite else (1 if sentido==1 else limite)
        cantidad=6+(admitida-1)%opciones
        return [cuencos,orden,primera,sentido,cantidad]

    filas=[]
    for registro in walk.registros():
        anio,i,j,apertura,cierre=registro
        if not 4999<=anio<=5001:
            continue
        opciones=min(17,j-i)-5
        assert 1<=opciones<=12
        primero=apertura+1
        correcta=salsa(primero,opciones)
        # En años de longitud par se toma el menor de los dos días centrales.
        for t in (primero,primero+1,(primero+cierre)//2,cierre):
            assert apertura<t<=cierre
            antigua=salsa(t,opciones)
            if t==primero:
                assert antigua==correcta
            filas.append([registro,t,antigua,correcta])
    assert len(filas)==12 and len({fila[1] for fila in filas})==12
    return filas



def exercise(out,source,old,run):
    wat,values=prepare(source,old)
    (out/"sonda.wat").write_text(wat,encoding="utf-8")
    (out/"esperado.json").write_bytes((q.ROOT/FIX).read_bytes())
    wasm=str(out/"sonda.wasm")
    run("compilar-sonda",["wat2wasm",str(out/"sonda.wat"),"-o",wasm])
    run("validar-sonda",["wasm-validate",wasm])
    for name,want in values.items():
        run(name,["wasmkit","run",wasm,name],want)
    return len(values)


def probe(out,raw,old,run):
    (out/"dut.wat").write_bytes(raw)
    run("compilar-dut",["wat2wasm",str(out/"dut.wat"),"-o",str(out/"dut.wasm")])
    run("validar-dut",["wasm-validate",str(out/"dut.wasm")])
    count=exercise(out,raw.decode(),old,run)
    return dict(head=os.environ["GITHUB_SHA"],blob=q.blob(raw),grupos=count,
                fuentes=56,registros=56,aceptacion="PENDIENTE",**summary())

def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    raw=(q.ROOT/q.SRC).read_bytes()

    q.check(q.ROOT,q.SRC,PIN,BASE)
    assert q.git("rev-parse","HEAD:"+FIX)==q.blob((q.ROOT/FIX).read_bytes())
    result=probe(out,raw,True,run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=40,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
