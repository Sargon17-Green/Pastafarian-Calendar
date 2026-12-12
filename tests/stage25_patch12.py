#!/usr/bin/env python3
"""PATCH12. El sucesor fijo se ejecuta y se descarta antes de consultar la copia."""
import json
from pathlib import Path
import subprocess
import sys
import stage24_discovery12 as d
from stage24_discovery12 import p,q

BASE="9c2970df3f6c79ae0368bb4c36338ad588f65ef0"
PIN="5bcc7dd43df88e700adaa71ac14f278109f13506"
PINS={**d.PINS,
      "tests/stage24_discovery12.py":"64e58a70c67112bb77e55e448cfd391e2f16ad96",
      d.FIX:"c0941201be9aad4b9ecdade49070dfec15a19b07",
      "artifacts/stage24-discovery12-acceptance-20261212.md":"c36fdeac969914ec7ed3adda1a16f26e7002cbbd"}
NAME="$oldNextBowlFixedName"


def delta(old):
    assert q.blob(old)==d.PIN
    text=old.decode()
    legacy=("  ;; PATCH12: el sucesor por nombre fijo ignora el orden de la gota 46.\n"
            "  ;; Se conserva el diagnóstico puro. Solo la búsqueda circular decide.\n"
            +d.LEGACY.replace("$qa12_fijo",NAME)+"\n")
    anchor="  (func $ask (param $bowlId i32)"
    start="    (if (i32.eqz (global.get $order46Ready)) (then unreachable))\n    (local.set $p (i32.const 0))"
    call="    (drop (call $oldNextBowlFixedName (local.get $queried)))\n"
    assert text.count(anchor)==text.count(start)==1
    result=text.replace(anchor,legacy+anchor).replace(start,call+start)
    assert result.count(NAME)==2 and result.count("(call $next46 ")==1
    assert result.replace(legacy,"",1).replace(call,"",1)==text
    return result.encode()


def regress(out,source,run):
    folder=out/"captura"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    wat,values=p.d.prepare(source)
    (folder/"sonda.wat").write_text(wat,encoding="utf-8")
    (folder/"esperado.json").write_bytes((q.ROOT/p.d.FIX).read_bytes())
    wasm=str(folder/"sonda.wasm")
    run("compilar",["wat2wasm",str(folder/"sonda.wat"),"-o",wasm])
    run("validar",["wasm-validate",wasm])
    for name,want in values.items():
        run(name,["wasmkit","run",wasm,name],want)
    p.test_latch(folder,source,run)
    run.__globals__["OUT"]=out
    p.regress(out,source,run)


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    old=subprocess.check_output(["git","show",BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    raw=(q.ROOT/q.SRC).read_bytes()
    assert raw==delta(old) and q.git("rev-parse","HEAD:"+q.SRC)==q.blob(raw)==PIN
    (out/"base.wat").write_bytes(old)
    result=d.probe(out,raw,"",NAME,run)
    regress(out,raw.decode(),run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=25,base=BASE,diagnostico="DESCARTADO",lecturas_de_copia=48)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
