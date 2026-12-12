#!/usr/bin/env python3
"""DISCOVERY19. Contrastar la clave numérica con la identidad del año y el día de cálculo."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage37_patch18 as p
from stage37_patch18 import q

BASE="b17b19b8fd1f097d498dca111bd79a5b99b28fc8"
PIN="2cd3ef2ff71149b8c5af5158c40d1c4ff9874c04"
PINS={**p.PINS,
      "tests/stage37_patch18.py":"64857f77f9f40eab57e340935a2eb8f7eda9058e",
      "artifacts/stage37-patch18-acceptance-20261212.md":"888a1f17898652a9d4c37dd3ab7344699d3a1bfe"}
FIX="artifacts/stage38-discovery19-expected-20261212.json"
LEGACY="""  ;; La clave histórica de la única estructura residente es el número de año.
  (global $legacyCacheNumber (mut i32) (i32.const 0))
  (global $legacyCacheValue (mut i32) (i32.const 0))
  (func $oldCacheGet (param $year i32) (result i32)
    (if (i32.eqz (global.get $legacyCacheValue)) (then (return (i32.const 0))))
    (if (call $w_cmp (global.get $legacyCacheNumber) (call $year_number (local.get $year)))
      (then (return (i32.const 0))))
    (global.get $legacyCacheValue))
  (func $oldCacheSet (param $year i32) (param $value i32)
    (global.set $legacyCacheNumber (call $w_copy (call $year_number (local.get $year))))
    (global.set $legacyCacheValue (local.get $value)))
"""
BASES=[(5000,-15055671,-15057703,-15053459),(5000,0,-1,578),
       (-1,-1,-5000,-30),(0,-(1<<63),0,2520),(2**62,2**63-2,2**59,2**59+3456),
       (-(1<<61),-(1<<60),-(1<<55),-(1<<55)+5778)]


def matrix():
    result=[]
    for i,record in enumerate(BASES):
        for mask in range(16):
            key,c,a,b=record
            query=[key+(1 if mask&8 else 0),c+(1 if mask&4 else 0),
                   a+(1 if mask&2 else 0),b-(1 if mask&1 else 0)]
            tag=46100000+1000*i
            result.append([i,mask,list(record),query,tag if query[0]==key else 0,
                           tag if query==list(record) else 0])
    return result


def summary():
    rows=matrix()
    return dict(consultas=len(rows),falsos_aciertos=sum(a!=b for *_,a,b in rows),
                aciertos_validos=sum(b!=0 for *_,b in rows),claves_ausentes=sum(a==0 for *_,a,b in rows))


def make(record):
    key,c,a,b=record
    parts=[f"(call $w_from_i64 (i64.const {v}))" for v in (key,-4,4,a,b)]
    return [f"(local.set $c (call $w_from_i64 (i64.const {c})))",
            "(local.set $y (call $year_new "+" ".join(parts)+"))"]


def prepare(source,old):
    rows=matrix()
    assert rows==json.loads((q.ROOT/FIX).read_bytes())
    functions=[LEGACY] if old else []
    if not old:assert LEGACY in source
    expected={}
    for i,record in enumerate(BASES):
        name=f"cache_{i}"
        tag=46100000+i*1000
        body=make(record)
        body+=["(call $oldCacheGet (local.get $y))"]
        values=[0]
        def put(v):
            op="(call $oldCacheSet (local.get $y)" if old else "(call $cachePutWithGuard (local.get $y) (local.get $c)"
            body.append(op+f" (i32.const {v}))")
        put(tag)
        # Mutar las entradas originales para revelar referencias no copiadas.
        for ptr in ["(local.get $c)"]+[f"(call $year_{field} (local.get $y))" for field in ("number","open_day","close_day")]:
            body.append(f"(call $w_add_small_signed_inplace {ptr} (i32.const 1))")
        for j,mask,stored,query,legacy,guarded in rows[i*16:(i+1)*16]:
            assert i==j
            body+=make(query)
            body.append("(call $oldCacheGet (local.get $y))")
            values.append(legacy)
            if not old:
                body.append("(call $cacheGetWithActionGuard (local.get $y) (local.get $c))")
                values.append(guarded)
        body+=make(rows[16*i+4][3])
        put(tag+40)
        for query in (record,rows[16*i+4][3]):
            body+=make(query)
            body.append("(call $oldCacheGet (local.get $y))")
            values.append(tag+40)
            if not old:
                body.append("(call $cacheGetWithActionGuard (local.get $y) (local.get $c))")
                values.append(tag+40 if query[1]!=record[1] else 0)
        body.append("(global.get $production_state)")
        values.append(0)
        expected[name]=values
        functions.append(f'  (func (export "{name}") (result '+" ".join(["i32"]*len(values))+
                         ") (local $c i32) (local $y i32)\n    "+"\n    ".join(body)+")")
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
    result.update(etapa=38,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
