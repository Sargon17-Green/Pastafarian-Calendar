#!/usr/bin/env python3
"""DISCOVERY15. Lado de la consulta y recorrido de puertas con índice firmado."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage29_patch14 as p
from stage29_patch14 import q

BASE="26e591e09a9ea398f718f042c44d12217b0486e7"
PIN="12cce730aeb97c61f975d4bbf1c6b6db86cf1b91"
PINS={**p.PINS,
      "tests/stage29_patch14.py":"e0108860112d49bfc0964e2f735a65b9a9a15b23",
      "artifacts/stage29-patch14-acceptance-20261212.md":"4d7edad9228d33d2b0d4c0553c7f33134edc7b71"}
FIX="artifacts/stage30-discovery15-expected-20261212.json"
import stage02_b03_signed_year_oracle as ref
PINS["tests/stage02_b03_signed_year_oracle.py"]="5e74848e5a121af6968c6bddf0989f66007b6fbb"
F=-15055671
LEGACY="""  (func $qa15_antigua (param $f i32) (param $magnitude i32) (result i32)
    (local $n i32)
    (local.set $n (call $w_copy (local.get $magnitude)))
    (call $w_set_sign (local.get $n) (i32.const 1))
    (call $w_add_signed (local.get $f) (local.get $n)))
"""


def matrix():
    # El oráculo de años de esta rama trabaja con desplazamientos desde F.
    rows=[]
    for n in [1,2,6,138,-F-1,-F,-F+1,2**30-1,2**30,2**60+1,2**63-1]:
        for sign in (1,-1):
            step=n*sign
            gap=42+ref.select(0,step,1,922)
            for direction in (['avance','retroceso'] if n in (1,2) else ['avance' if sign<0 else 'retroceso']):
                idx=(step-1 if sign>0 else step) if direction=='avance' else (step if sign>0 else step+1)
                rows.append([step,idx,direction,F+n,F+step,42+ref.select(0,n,1,922),gap])
    return rows


def summary():
    rows=matrix()
    return dict(casos=len(rows),dias_distintos=sum(r[3]!=r[4] for r in rows),
                intervalos_distintos=sum(r[5]!=r[6] for r in rows))


def prepare(source,old):
    rows=matrix()
    assert rows==json.loads((q.ROOT/FIX).read_bytes())
    func=source.split("  (func $gate_gap_wide ",1)[1].split("    (call $sauce_wide ",1)[0]
    # Cuerpo exacto hasta el argumento de la salsa. El intervalo se observa
    # aparte al recorrer el llamador real, que no utiliza esta copia.
    assert func.count("(local.set $q ")>=1
    functions=["  (func $qa15_dia "+func+"    (local.get $q))"]
    if old: functions.append(LEGACY)
    legacy="$qa15_antigua" if old else "$oldGateQuestionDay"
    expected={}
    for i,(step,idx,direction,bad,day,oldgap,gap) in enumerate(rows):
        name=f"puerta_{i:02}"
        sign=1 if step>0 else -1
        caller="$forward_gap_for_index" if direction=="avance" else "$backward_gap_for_index"
        body=[f"(local.set $m (call $w_from_i64 (i64.const {step})))",
              f"(local.set $i (call $w_from_i64 (i64.const {idx})))",
              f"(local.set $f (call $w_from_i64 (i64.const {F})))"]
        values=[]
        def observe(expr,x):
            v=p.d.words(abs(x))
            body.extend([f"(local.set $a {expr})","(call $w_sign (local.get $a))","(call $w_len (local.get $a))"])
            body.extend(f"(call $w_limb (local.get $a) (i32.const {j}))" for j in range(v[0]))
            # WasmKit imprime el patrón i32 sin signo. Solo se codifica la palabra del signo.
            values.extend([((x>0)-(x<0)) & 0xffffffff]+v)
        observe(f"(call {legacy} (local.get $f) (local.get $m))",bad)
        observe(f"(call $qa15_dia (local.get $m) (i32.const {sign}))",day)
        body+=["(local.set $mark (global.get $W_HEAP))",f"(call {caller} (local.get $i))",
               "(i32.eq (local.get $mark) (global.get $W_HEAP))"]
        values+=[gap,1]
        observe("(local.get $i)",idx)
        observe("(local.get $m)",step)
        observe("(local.get $f)",F)
        expected[name]=values
        functions.append(f'  (func (export "{name}") (result '+" ".join(["i32"]*len(values))+")\n"+
                         "    (local $m i32) (local $i i32) (local $f i32) (local $a i32) (local $mark i32)\n    "+
                         "\n    ".join(body)+")")
    return q.overlay(source,functions),expected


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
    result.update(etapa=30,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
