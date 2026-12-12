#!/usr/bin/env python3
"""PATCH07. La tabla física de doce filas conserva la indexación de legado."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import stage14_discovery07 as q

BASE = "6df1319b1521d78608cb8f6db6a8663d6e0dd0cf"
PIN = "7da1cc7dadc220440c128c67f3a576a51467be28"
TEST = "tests/stage14_discovery07.py"
ACTA = "artifacts/stage14-discovery07-acceptance-20261212.md"


def prepare(raw, old):
    assert q.blob(raw) == PIN and q.blob(old) == q.DUT
    text = raw.decode()
    previous = old.decode()
    start = '  (data (i32.const 32600)\n'
    prefix = ('  ;; PATCH07: el índice directo de legado desplazaría las once lecturas.\n'
              '  ;; Se mantiene ese índice y se reserva la fila 0. La antigua fila g-1 ocupa g.\n'
              + start + '    "' + '\\00'*20 + '"\n')
    assert text.count(prefix) == text.count(q.DIRECT) == 1
    assert text.replace(prefix,start).replace(q.DIRECT,q.ACTUAL) == previous
    head,tail = q.loop(text)
    prior,tail0 = q.loop(previous)
    assert tail == tail0 and head == prior.replace(q.ACTUAL,q.DIRECT)
    rows = [[0]*5]+q.oracle()
    assert q.table(text) == rows and q.table(previous) == rows[1:]
    functions = [q.probe("directa",head,tail,32840)]
    functions.append('  (func (export "cero") (result i32 i32 i32 i32 i32) '+
                     " ".join(f"(i32.load (i32.const {p}))" for p in range(32600,32620,4))+")")
    return q.overlay(text, functions), dict(directa=q.expected(rows,1), cero=rows[0])


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    q.check(q.ROOT,TEST,"2385df09d6307b7e1a9d562ea41d9bd4bb3c8426",BASE)
    q.check(q.ROOT,ACTA,"1b83cdf55636f149877810896ebe2eecd09083ae",BASE)
    run = q.locks(out,BASE)
    assert q.git("rev-parse","HEAD:"+q.SRC) == PIN
    raw = (q.ROOT/q.SRC).read_bytes()
    old = subprocess.check_output(["git","show",BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    instrumented,want = prepare(raw,old)
    (out/"base.wat").write_bytes(old)
    (out/"dut.wat").write_bytes(raw)
    (out/"sonda.wat").write_text(instrumented,encoding="utf-8")
    (out/"esperado.json").write_text(json.dumps(want,indent=2)+"\n")
    (out/"matriz07.json").write_bytes((q.ROOT/q.FIX).read_bytes())
    for name in ("dut","sonda"):
        run("compilar-"+name,["wat2wasm",str(out/(name+".wat")),"-o",str(out/(name+".wasm"))])
        run("validar-"+name,["wasm-validate",str(out/(name+".wasm"))])
    for name,values in want.items():
        run(name,["wasmkit","run",str(out/"sonda.wasm"),name],values)
    import regresiones_motor
    regresiones_motor.ejecutar(out/"regresiones",PIN)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result=dict(etapa=15,head=os.environ["GITHUB_SHA"],base=BASE,blob=PIN,
                sha256=hashlib.sha256(raw).hexdigest(),indice_cero=[0]*5,filas=11,
                fuera_de_tabla=0,centinelas=4,palabras_inmutables=64,
                fuentes=56,registros=56,native="PASS",aceptacion="PENDIENTE")
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
