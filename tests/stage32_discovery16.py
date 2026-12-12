#!/usr/bin/env python3
"""DISCOVERY16. Comparar los máximos de año en las tres rutas de candidatos."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage31_patch15 as p
from stage31_patch15 import q

BASE="167640aba2eb7009e06d3e68ec90ed83254994b4"
PIN="e38548c9db7b99e1f767d47956d040c604e575cb"
PINS={**p.PINS,
      "tests/stage31_patch15.py":"bedc2a5abe8c0d64c95d9dd7a56a06757b2470e4",
      "artifacts/stage31-patch15-acceptance-20261212.md":"326e6b5e2faf2a6ad0c4a9024e20e3da418c9a1c"}
FIX="artifacts/stage32-discovery16-expected-20261212.json"
LEGACY="""  (global $LEGACY_YEAR_MAX i32 (i32.const 5781))
  (func $legacyYearTooLong (param $length i32) (result i32)
    (i32.gt_u (local.get $length) (global.get $LEGACY_YEAR_MAX)))
"""
ROUTES=[("$next_year_wide","length","countDone","(call $gate_table_store"),
        ("$previous_year_wide","length","countDone","(call $gate_table_store"),
        ("$year5000_wide","L","countJDone","(local.set $bucket (i32.sub")]


def matrix():
    result=[]
    for lo,hi in [(0,251),(252,5777),(5778,5778),(5779,5779),(5780,5780),(5781,5781),(5782,6741),(6742,11556)]:
        values=range(lo,hi+1)
        a=[x for x in values if 252<=x<=5781]
        b=[x for x in values if 252<=x<=5778]
        result.append([lo,hi,len(a),sum(a),len(b),sum(b)])
    return result


def summary():
    return dict(longitudes=11557,rutas=3,divergencias_por_ruta=3,admitidas_por_longitud=5527)


def prepare(source,old):
    rows=matrix()
    assert rows==json.loads((q.ROOT/FIX).read_bytes())
    functions=[LEGACY] if old else []
    values={}
    for i,(route,var,exitlabel,store) in enumerate(ROUTES):
        body=source.split("  (func "+route+" ",1)[1].split("\n  (func ",1)[0]
        expr="(i32.gt_u (local.get $"+var+") (i32.const 5778))" if old else "(call $rejectYearAfterLegacy (local.get $"+var+"))"
        guard="(br_if $"+exitlabel+" "+expr+")"
        assert body.count(guard)==1 and body.index(guard)<body.index(store)<body.index("(call $choose_small_n ")
        assert "(i32.ge_u (local.get $"+var+") (i32.const 252))" in body
        # Reutilizar la condición exacta en una copia con la misma salida de bloque.
        functions.append(f"""  (func $qa16_ruta{i} (param ${var} i32) (result i32)
    (block ${exitlabel}
      {guard}
      (return (i32.ge_u (local.get ${var}) (i32.const 252))))
    (i32.const 0))""")
        for j,(lo,hi,na,sa,nb,sb) in enumerate(rows):
            name=f"limite_{i}_{j}"
            values[name]=[na,sa,nb,sb,na-nb,hi+1,665532,749436]
            functions.append(f"""  (func (export "{name}") (result i32 i32 i32 i32 i32 i32 i32 i32)
    (local $x i32) (local $a i32) (local $b i32)
    (local $ca i32) (local $sa i32) (local $cb i32) (local $sb i32) (local $dif i32)
    (i32.store (i32.const 65532) (i32.const 665532))
    (i32.store (i32.const 149436) (i32.const 749436))
    (local.set $x (i32.const {lo}))
    (loop $otra
      (local.set $a (i32.and (i32.ge_u (local.get $x) (i32.const 252))
                               (i32.eqz (call $legacyYearTooLong (local.get $x)))))
      (local.set $b (call $qa16_ruta{i} (local.get $x)))
      (if (local.get $a) (then (local.set $ca (i32.add (local.get $ca) (i32.const 1)))
                               (local.set $sa (i32.add (local.get $sa) (local.get $x)))))
      (if (local.get $b) (then (local.set $cb (i32.add (local.get $cb) (i32.const 1)))
                               (local.set $sb (i32.add (local.get $sb) (local.get $x)))))
      (local.set $dif (i32.add (local.get $dif) (i32.ne (local.get $a) (local.get $b))))
      (local.set $x (i32.add (local.get $x) (i32.const 1)))
      (br_if $otra (i32.le_u (local.get $x) (i32.const {hi}))))
    (local.get $ca) (local.get $sa) (local.get $cb) (local.get $sb)
    (local.get $dif) (local.get $x) (i32.load (i32.const 65532)) (i32.load (i32.const 149436)))""")
    return q.overlay(source,functions),values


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
    result.update(etapa=32,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
