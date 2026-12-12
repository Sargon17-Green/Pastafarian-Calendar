#!/usr/bin/env python3
"""PATCH20. Aislar la salsa original de los selectores de estructura."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage40_discovery20 as d
from stage40_discovery20 import p,q

BASE="4a5a2534ee2086f283276531bfbe9a1d6af8aaa1"
PIN="1c9171c678d3acb7cdaea13831e3b946f05287dc"
PINS={**d.PINS,
      "tests/stage40_discovery20.py":"f324f39529229fd20dab83c15470a13ac8c9f5dc",
      "artifacts/stage40-discovery20-acceptance-20261212.md":"0ebe42a61d5a57cb6ddad372a11f163bf33f7e9b",
      "artifacts/stage40-discovery20-expected-20261212.json":"c38a00d10bae29bdc48d3afb45e43144b0b5009f"}
PATCH="""  ;; PATCH20. La salsa inicial dependía de la fecha consultada. Se ejecuta
  ;; siempre y se sustituye antes de elegir si esa fecha no abre el año.
  (func $structureSaucePatch (param $cDay i32) (param $originalTargetDay i32) (param $year i32)
    (local $firstDay i32) (local $mark i32)
    (call $oldStructureSauce (local.get $cDay) (local.get $originalTargetDay))
    (local.set $mark (global.get $W_HEAP))
    (local.set $firstDay (call $w_copy (call $year_open_day (local.get $year))))
    (call $w_add_small_signed_inplace (local.get $firstDay) (i32.const 1))
    (if (call $w_cmp (local.get $originalTargetDay) (local.get $firstDay))
      (then (call $sauce_wide (local.get $cDay) (local.get $firstDay))))
    (global.set $W_HEAP (local.get $mark)))

"""


def delta(old):
    assert q.blob(old)==d.PIN
    source=old.decode()
    text=source
    changes=[]
    def update(a,b):
        nonlocal text
        assert text.count(a)==1
        changes.append((a,b))
        text=text.replace(a,b)
    params="(param $cDay i32) (param $year i32)"
    for fn in ["  (func $build_year_structure_wide\n    ","  (func $cachedYearStructure "]:
        update(fn+params,fn+params+" (param $originalTargetDay i32)")
    for fn,t in [("$cachedYearStructure","$tDay"),("$build_year_structure_wide","$originalTargetDay")]:
        call="(call "+fn+" (local.get $cDay) (local.get $year)"
        update(call+")",call+" (local.get "+t+"))")
    line="    (local $firstDay i32) (local $i i32)\n\n    (call $s_init_constants)\n    (local.set $G "
    update(line,line.replace("(local $firstDay i32) ",""))
    first=text.index("    (local.set $firstDay ",text.index("  (func $build_year_structure_wide"))
    block=text[first:text.index("\n\n",first)]
    assert block.endswith("(call $sauce_wide (local.get $cDay) (local.get $firstDay))")
    update(block,"    (call $structureSaucePatch (local.get $cDay) (local.get $originalTargetDay) (local.get $year))")
    anchor="  (func $build_year_structure_wide\n"
    update(anchor,d.LEGACY+"\n"+PATCH+anchor)
    assert PATCH.index("$oldStructureSauce")<PATCH.index("$w_cmp")<PATCH.index("$sauce_wide")
    body=text.split(anchor)[1].split("  (global $legacyCacheNumber")[0]
    assert body.index("$structureSaucePatch")<body.index("$s_select_family")
    assert "$sauce_wide" not in body and "$ask " not in PATCH and "$s_select_family" not in PATCH
    reverse=text
    for a,b in reversed(changes):
        assert reverse.count(b)==1
        reverse=reverse.replace(b,a)
    assert reverse==source
    return text.encode()


def trace(out,source,run):
    # Solo en esta copia, registrar los destinos de la salsa en vez de calcularla.
    code=(d.LEGACY+PATCH).replace("$oldStructureSauce","$qa20_old").replace("$structureSaucePatch","$qa20_new")
    assert code.count("(call $sauce_wide ")==2
    code=code.replace("(call $sauce_wide ","(call $qa20_log ")
    functions=[code,"""  (global $qa20_calls (mut i32) (i32.const 0))
  (global $qa20_a (mut i32) (i32.const 0))
  (global $qa20_b (mut i32) (i32.const 0))
  (func $qa20_log (param $c i32) (param $t i32)
    (if (i32.ne (call $w_sign (local.get $t)) (i32.const -1)) (then unreachable))
    (if (i32.ne (call $w_len (local.get $t)) (i32.const 1)) (then unreachable))
    (if (global.get $qa20_calls)
      (then (global.set $qa20_b (call $w_limb (local.get $t) (i32.const 0))))
      (else (global.set $qa20_a (call $w_limb (local.get $t) (i32.const 0)))))
    (global.set $qa20_calls (i32.add (global.get $qa20_calls) (i32.const 1))))"""]
    body=[]
    want=[]
    for (year,oi,ci,a,b),t,_,_ in d.matrix():
        body+=p.d.make([year,d.ref.ANCHOR,a,b])
        body.extend(["(global.set $qa20_calls (i32.const 0))","(global.set $qa20_b (i32.const 0))",
                     f"(local.set $t (call $w_from_i64 (i64.const {t})))",
                     "(local.set $mark (global.get $W_HEAP))",
                     "(call $qa20_new (local.get $c) (local.get $t) (local.get $y))",
                     "(global.get $qa20_calls)","(global.get $qa20_a)","(global.get $qa20_b)",
                     "(i32.eq (local.get $mark) (global.get $W_HEAP))"])
        want.extend([1 if t==a+1 else 2,-t,0 if t==a+1 else -(a+1),1])
    functions.append('  (func (export "traza") (result '+" ".join(["i32"]*len(want))+
                     ") (local $c i32) (local $y i32) (local $t i32) (local $mark i32)\n    "+"\n    ".join(body)+")")
    (out/"traza.wat").write_text(q.overlay(source,functions),encoding="utf-8")
    wasm=str(out/"traza.wasm")
    run("compilar-traza",["wat2wasm",str(out/"traza.wat"),"-o",wasm])
    run("validar-traza",["wasm-validate",wasm])
    run("traza",["wasmkit","run",wasm,"traza"],want)

def integration(out,source,run):
    # La construcción y la validación se observan mediante dos colaboradores
    # instrumentados. El despacho y los accesos a la caché son los del candidato.
    start=source.index("  (func $cachedYearStructure ")
    direct=source[start:source.index("\n\n",start)]
    for a,b in [("$cachedYearStructure","$qa19_cache"),("$build_year_structure_wide","$qa19_build"),
                ("$s_validate_structure","$qa19_validate")]:
        assert direct.count(a)==1
        direct=direct.replace(a,b)
    functions=[direct,"""  (global $qa19_calls (mut i32) (i32.const 0))
  (global $qa19_checks (mut i32) (i32.const 0))
  (func $qa19_build (param i32 i32 i32) (result i32)
    (if (global.get $legacyCacheValue) (then unreachable))
    (global.set $qa19_calls (i32.add (global.get $qa19_calls) (i32.const 1)))
    (i32.add (global.get $qa19_calls) (i32.const 60000)))
  (func $qa19_validate (param $value i32) (result i32)
    (if (global.get $legacyCacheValue) (then unreachable))
    (global.set $qa19_checks (i32.add (global.get $qa19_checks) (i32.const 1)))
    (i32.eq (local.get $value) (i32.add (global.get $qa19_checks) (i32.const 60000))))"""]
    body=[]
    want=[]
    prev=None
    count=0
    for mask in (0,0,4,4,0,2,0,1,0,8,8,0):
        record=p.d.matrix()[mask][3]
        if record!=prev:count+=1
        prev=record
        body.extend(p.d.make(record))
        body+=["(call $qa19_cache (local.get $c) (local.get $y) (local.get $c))","(global.get $qa19_calls)","(global.get $qa19_checks)"]
        want.extend([60000+count,count,count])
    functions.append('  (func (export "secuencia") (result '+" ".join(["i32"]*len(want))+
                     ") (local $c i32) (local $y i32)\n    "+"\n    ".join(body)+")")
    (out/"integracion.wat").write_text(q.overlay(source,functions),encoding="utf-8")
    wasm=str(out/"integracion.wasm")
    run("compilar-integracion",["wat2wasm",str(out/"integracion.wat"),"-o",wasm])
    run("validar-integracion",["wasm-validate",wasm])
    run("secuencia",["wasmkit","run",wasm,"secuencia"],want)


def regress(out,source,run):
    trace(out,source,run)
    folder=out/"parche19"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    p.d.exercise(folder,source,False,run)
    integration(folder,source,run)
    run.__globals__["OUT"]=out
    folder=out/"parche18"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    p.p.d.exercise(folder,source,False,run)
    run.__globals__["OUT"]=out
    p.p.regress(out,source,run)


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    raw=(q.ROOT/q.SRC).read_bytes()

    old=subprocess.check_output(["git","show",BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    assert raw==delta(old) and q.git("rev-parse","HEAD:"+q.SRC)==q.blob(raw)==PIN
    (out/"base.wat").write_bytes(old)
    result=d.probe(out,raw,False,run)
    regress(out,raw.decode(),run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=41,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
