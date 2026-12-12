#!/usr/bin/env python3
"""PATCH19. Guardar la estructura con copia del día de cálculo y de ambas puertas."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage38_discovery19 as d
from stage38_discovery19 import p,q

BASE="ee48f55f87cfb9da1eea42cca8cff10fdc6217f6"
PIN="bb7a4297c27c87fe704172c48a01ec296c01d3f5"
PINS={**d.PINS,
      "tests/stage38_discovery19.py":"da52beb94bb024eed277a7a52f55643fde2750ed",
      "artifacts/stage38-discovery19-acceptance-20261212.md":"60648629f06b349d9e1c0ca2455ac06068537006",
      "artifacts/stage38-discovery19-expected-20261212.json":"5053d43955b479ce9b5d63dd7b177e327c3c2e4b"}
PATCH="""  ;; PATCH19. La estructura y sus vectores tienen una sola residencia.
  ;; La clave numérica heredada no identifica el cálculo ni las dos puertas.
  (global $cacheCalculationDay (mut i32) (i32.const 0))
  (global $cacheOpenDay (mut i32) (i32.const 0))
  (global $cacheCloseDay (mut i32) (i32.const 0))
  (func $cacheGetWithActionGuard (param $year i32) (param $c i32) (result i32)
    (local $value i32)
    (local.set $value (call $oldCacheGet (local.get $year)))
    (if (i32.eqz (local.get $value)) (then (return (i32.const 0))))
    (if (call $w_cmp (global.get $cacheCalculationDay) (local.get $c)) (then (return (i32.const 0))))
    (if (call $w_cmp (global.get $cacheOpenDay) (call $year_open_day (local.get $year))) (then (return (i32.const 0))))
    (if (call $w_cmp (global.get $cacheCloseDay) (call $year_close_day (local.get $year))) (then (return (i32.const 0))))
    (local.get $value))

  (func $cachePutWithGuard (param $year i32) (param $c i32) (param $value i32)
    (local $day i32) (local $open i32) (local $close i32)
    (if (i32.eqz (local.get $value)) (then unreachable))
    (local.set $day (call $w_copy (local.get $c)))
    (local.set $open (call $w_copy (call $year_open_day (local.get $year))))
    (local.set $close (call $w_copy (call $year_close_day (local.get $year))))
    (global.set $legacyCacheValue (i32.const 0))
    (global.set $cacheCalculationDay (local.get $day))
    (global.set $cacheOpenDay (local.get $open))
    (global.set $cacheCloseDay (local.get $close))
    (call $oldCacheSet (local.get $year) (local.get $value)))

  (func $cachedYearStructure (param $cDay i32) (param $year i32) (result i32)
    (local $entry i32)
    (local.set $entry (call $cacheGetWithActionGuard (local.get $year) (local.get $cDay)))
    (if (local.get $entry) (then (return (local.get $entry))))
    ;; Invalidar antes de tocar los vectores compartidos y publicar solo tras validar.
    (global.set $legacyCacheValue (i32.const 0))
    (local.set $entry (call $build_year_structure_wide (local.get $cDay) (local.get $year)))
    (if (i32.eqz (call $s_validate_structure (local.get $entry))) (then unreachable))
    (call $cachePutWithGuard (local.get $year) (local.get $cDay) (local.get $entry))
    (local.get $entry))

"""


def delta(old):
    assert q.blob(old)==d.PIN
    source=old.decode()
    anchor="  (func $resolve_year_structure_wide"
    call="(local.set $structure (call $build_year_structure_wide (local.get $cDay) (local.get $year)))"
    new=call.replace("$build_year_structure_wide","$cachedYearStructure")
    assert source.count(anchor)==source.count(call)==1
    helpers=d.LEGACY+"\n"+PATCH
    result=source.replace(call,new).replace(anchor,helpers+anchor)
    assert result.count("(call $oldCacheGet ")==result.count("(call $oldCacheSet ")==1
    assert result.count("(call $build_year_structure_wide ")==result.count("(call $cachedYearStructure ")==1
    assert result.replace(helpers,"",1).replace(new,call,1)==source
    return result.encode()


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
  (func $qa19_build (param i32 i32) (result i32)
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
        record=d.matrix()[mask][3]
        if record!=prev:count+=1
        prev=record
        body.extend(d.make(record))
        body+=["(call $qa19_cache (local.get $c) (local.get $y))","(global.get $qa19_calls)","(global.get $qa19_checks)"]
        want.extend([60000+count,count,count])
    functions.append('  (func (export "secuencia") (result '+" ".join(["i32"]*len(want))+
                     ") (local $c i32) (local $y i32)\n    "+"\n    ".join(body)+")")
    (out/"integracion.wat").write_text(q.overlay(source,functions),encoding="utf-8")
    wasm=str(out/"integracion.wasm")
    run("compilar-integracion",["wat2wasm",str(out/"integracion.wat"),"-o",wasm])
    run("validar-integracion",["wasm-validate",wasm])
    run("secuencia",["wasmkit","run",wasm,"secuencia"],want)


def regress(out,source,run):
    integration(out,source,run)
    folder=out/"parche18"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    p.d.exercise(folder,source,False,run)
    run.__globals__["OUT"]=out
    p.regress(out,source,run)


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
    result.update(etapa=39,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
