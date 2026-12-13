#!/usr/bin/env python3
"""PATCH25. El legado se ejecuta en producción y se sobrescribe con el recuento inclusivo."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import stage50_discovery25 as d
from stage50_discovery25 import q

BASE="f8caddd440ac59b87065b870b8c6c4e374d2d4a5"
PIN="9136d131f72cb43abebedbdda13aed4e10e53b5d"
PINS={**d.PINS,
      "tests/stage50_discovery25.py":"fb21e719b2d88b60aeb8c3d1e4bc81b8513ac8fa",
      d.FIX:"45a70a69f6985773eed2349ff2ef436eff7e7d1a",
      "artifacts/stage50-discovery25-acceptance-20261213.md":"497046c62d3ceb3fbec6ef96d86e510ae534475a"}
LEGACY="  ;; PATCH25. Ejecutar la estimación contigua histórica, aunque no sea la respuesta del mes.\n  (func $oldContiguousMonthDayGuess (param $t i32) (param $first i32) (result i32)\n    (if (i32.lt_s (call $w_cmp (local.get $t) (local.get $first)) (i32.const 0)) (then unreachable))\n    (i32.add (call $w_diff_small_owned (local.get $t) (local.get $first)) (i32.const 1)))\n\n"
ANCHOR="  (func $resolve_year_structure_wide\n"
LOCAL="    (local $monthName i32) (local $dayInMonth i32) (local $p i32)\n"
LOCAL_NEW="    (local $monthName i32) (local $dayInMonth i32) (local $p i32)\n    (local $legacyMark i32) (local $yearFirstDay i32)\n"
START="    (local.set $p (i32.const 0))\n    (local.set $dayInMonth (i32.const 0))\n    (block $monthCountDone"
CORRECTED="    ;; El cálculo antiguo se ejecuta realmente; luego se pisa su resultado.\n    (local.set $legacyMark (global.get $W_HEAP))\n    (local.set $yearFirstDay (call $w_copy (call $year_open_day (local.get $year))))\n    (call $w_add_small_signed_inplace (local.get $yearFirstDay) (i32.const 1))\n    (local.set $dayInMonth (call $oldContiguousMonthDayGuess (local.get $tDay) (local.get $yearFirstDay)))\n    (global.set $W_HEAP (local.get $legacyMark))\n    (local.set $p (i32.const 0))\n    (local.set $dayInMonth (i32.const 0))\n    (block $monthCountDone"
EDITS=[(ANCHOR,LEGACY+ANCHOR),(LOCAL,LOCAL_NEW),(START,CORRECTED)]

def delta(raw):
    assert q.blob(raw)==d.PIN
    old=raw.decode()
    current=old
    for a,b in EDITS:
        assert current.count(a)==1
        current=current.replace(a,b,1)
    reverse=current
    for a,b in reversed(EDITS):
        assert reverse.count(b)==1
        reverse=reverse.replace(b,a,1)
    assert reverse==old
    assert current.count("(call $oldContiguousMonthDayGuess ")==1
    assert "(i32.gt_u (local.get $p) (local.get $offset0))" in current
    return current.encode()

def prepare(old,source,fixtures):
    before,want=d.prepare(old,fixtures)
    edge=len(old.rstrip())-1
    suffix=old[edge:]
    extra=before[edge:-len(suffix)]
    assert before==old[:edge]+extra+suffix
    assert extra.count(d.LEGACY)==1
    extra=extra.replace(d.LEGACY,"",1).replace("$qa50_oldContiguousMonthDayGuess","$oldContiguousMonthDayGuess")
    rows=sum(len(f["expected"]) for f in fixtures)
    assert extra.count("(call $oldContiguousMonthDayGuess ")==rows
    normal=q.overlay(source,[extra])
    # La segunda sonda mide llamadas sin introducir estado semántico en el DUT.
    hook="  (func $oldContiguousMonthDayGuess (param $t i32) (param $first i32) (result i32)\n"
    counter="  (global $qa51_calls (mut i32) (i32.const 0))\n"
    add="    (global.set $qa51_calls (i32.add (global.get $qa51_calls) (i32.const 1)))\n"
    assert source.count(hook)==1
    traced=source.replace(hook,counter+hook+add,1)
    assert traced.replace(counter+hook+add,hook,1)==source
    lines=[]
    calls=0
    count=0
    for line in extra.splitlines():
        if '(func (export "casos_' in line:
            count=0
        lines.append(line)
        if "(local.set $r (call $resolve_year_structure_wide " in line:
            count+=2
            calls+=1
            lines.append(f"    (if (i32.ne (global.get $qa51_calls) (i32.const {count})) (then unreachable))")
    assert calls==rows
    return normal,q.overlay(traced,["\n".join(lines)]),want

def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    old=subprocess.check_output(["git","show",BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    raw=(q.ROOT/q.SRC).read_bytes()
    assert raw==delta(old) and q.git("rev-parse","HEAD:"+q.SRC)==q.blob(raw)==PIN
    f=(q.ROOT/d.FIX).read_bytes()
    fixtures=json.loads(f)
    normal,traced,want=prepare(old.decode(),raw.decode(),fixtures)
    (out/"base.wat").write_bytes(old)
    (out/"dut.wat").write_bytes(raw)
    (out/"sonda.wat").write_text(normal,encoding="utf-8")
    (out/"traza.wat").write_text(traced,encoding="utf-8")
    (out/"matriz25.json").write_bytes(f)
    (out/"esperado.json").write_text(json.dumps(want,indent=2)+"\n")
    for name in ("dut","sonda","traza"):
        run("compilar-"+name,["wat2wasm",str(out/(name+".wat")),"-o",str(out/(name+".wasm"))])
        run("validar-"+name,["wasm-validate",str(out/(name+".wasm"))])
    for name,values in want.items():
        run(name,["wasmkit","run",str(out/"sonda.wasm"),name],values)
        run("traza_"+name,["wasmkit","run",str(out/"traza.wasm"),name],values)
    reg=out/"regresion24"
    reg.mkdir()
    run.__globals__["OUT"]=reg
    previous=d.p.d.probe(reg,raw,False,run)
    d.p.regress(reg,raw.decode(),run)
    run.__globals__["OUT"]=out
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    rows=[r for item in fixtures for r in item["expected"]]
    summary=dict(etapa=51,head=os.environ["GITHUB_SHA"],base=BASE,blob=PIN,
                 sha256=hashlib.sha256(raw).hexdigest(),casos=len(rows),
                 sustituciones=sum(r[0]!=r[-1] for r in rows),
                 coincidencias=sum(r[0]==r[-1] for r in rows),
                 grupos=len(want),llamadas_reales_trazadas=len(rows),
                 fuentes=56,registros=56,regresion24=previous,native="PASS",aceptacion="PENDIENTE")
    (out/"resumen.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary),flush=True)

if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
