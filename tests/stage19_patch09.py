#!/usr/bin/env python3
"""PATCH09. El bucle de legado usa posiciones. El adaptador resuelve los cuencos."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage18_discovery09 as d
from stage18_discovery09 import q

BASE = "e4fa8e0a5214d78ab4bea09c8eb3ea27af360434"
PIN = "f6f074a6ccf7f3bcfbc83dc1ced761a0050a589a"
PINS = {**d.PINS,
        "tests/stage18_discovery09.py":"da78e140b314a7a9fac68ba7437e40a9f9b383be",
        d.FIX:"3b07a6e2cf646d24e6efa8a14c7059f5c5f42014",
        "artifacts/stage18-discovery09-acceptance-20261212.md":"28094f5de84c84158a12142f7ab84855f8cb13e1"}
ALIAS = """  ;; PATCH09: el legado pide posiciones fijas. Para conservar ese contrato se
  ;; instala una copia del orden y cada lectura de vertido resuelve el alias.
  (global $BOWL_ALIAS i32 (i32.const 30912))

  (func $aliasAddress (param $p i32) (result i32)
    (if (i32.gt_u (i32.sub (local.get $p) (i32.const 1)) (i32.const 5)) (then unreachable))
    (i32.add (global.get $BOWL_ALIAS) (i32.mul (i32.sub (local.get $p) (i32.const 1)) (i32.const 4))))

  (func $installOrderAliases (local $p i32) (local $id i32) (local $seen i32)
    (local.set $p (i32.const 1))
    (block $done (loop $again
      (br_if $done (i32.gt_u (local.get $p) (i32.const 6)))
      (local.set $id (call $order_id (local.get $p)))
      (if (i32.gt_u (i32.sub (local.get $id) (i32.const 1)) (i32.const 5)) (then unreachable))
      (local.set $seen (i32.or (local.get $seen) (i32.shl (i32.const 1) (local.get $id))))
      (i32.store (call $aliasAddress (local.get $p)) (local.get $id))
      (local.set $p (i32.add (local.get $p) (i32.const 1))) (br $again)))
    (if (i32.ne (local.get $seen) (i32.const 126)) (then unreachable)))

  (func $bowlByLegacyPosition (param $p i32) (result i32)
    (call $old_bowl (i32.load (call $aliasAddress (local.get $p)))))

"""
INSTALL = "      (call $installOrderAliases)\n"
OLD = "(call $old_bowl (local.get $id))"
NEW = "(call $bowlByLegacyPosition (local.get $id))"


def delta(old):
    assert q.blob(old)==d.PIN
    text = old.decode()
    actual,legacy = d.actual_legacy(text)
    assert legacy.count(OLD)==text.count(actual)==text.count("  (func $apply_drops\n")==1
    new = INSTALL+legacy.replace(OLD,NEW)
    anchor = "  (func $apply_drops\n"
    candidate = text.replace(anchor,ALIAS+anchor).replace(actual,new)
    assert candidate.replace(ALIAS,"").replace(new,actual)==text
    assert candidate.count(NEW)==candidate.count(INSTALL)==1
    return candidate.encode()


def pair(text):
    # La propia copia WAT comprueba incluso los alias 4..6, invisibles en la aritmética.
    loop = d.block(text)
    assert loop.count(d.FIXED)==loop.count(NEW)==1
    assert INSTALL+loop in text and ALIAS in text
    tests = [d.ensure(f"(i32.load (i32.const {30912+4*i}))",f"(i32.load (i32.const {30720+4*i}))")
             for i in range(6)]
    marks = [30908,30936]
    before = [f"(i32.store (i32.const {a}) (i32.const {a+800000}))" for a in marks]
    before += [f"(i32.store (i32.const {30912+4*i}) (i32.const 99))" for i in range(6)]
    tests += [d.ensure(f"(i32.load (i32.const {a}))",d.const(a+800000)) for a in marks]
    return "\n".join(before)+INSTALL+loop+"\n".join(tests),loop.replace(NEW,OLD)


def regress(out,source,run):
    # Recuperar el llamador sin adaptación, usando el legado real del candidato.
    pre = subprocess.check_output(["git","show",d.p.BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    _,caller = d.p.delta(pre)
    assert source.count("(func $oldPermutationUnrank0 ")==1
    folder = out/"orden"
    folder.mkdir()
    (folder/"esperado.json").write_bytes((q.ROOT/d.p.d.FIX).read_bytes())
    run.__globals__["OUT"] = folder
    wat,values = d.p.d.prepare(source,caller)
    head,tail = q.loop(source)
    rows = [[0]*5]+q.oracle()
    assert q.table(source)==rows and head.count(q.DIRECT)==1
    wat = q.overlay(wat,[q.probe("moliendas",head,tail,32840)])
    values["moliendas"] = q.expected(rows,1)
    (folder/"orden.wat").write_text(wat,encoding="utf-8")
    wasm = str(folder/"orden.wasm")
    run("compilar",["wat2wasm",str(folder/"orden.wat"),"-o",wasm])
    run("validar",["wasm-validate",wasm])
    for name,want in values.items():
        run(name,["wasmkit","run",wasm,name],want)
    run.__globals__["OUT"] = out
    import regresiones_motor
    regresiones_motor.ejecutar(out/"regresiones",q.blob(source.encode()))


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run = q.locks(out,BASE)
    old = subprocess.check_output(["git","show",BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    raw = (q.ROOT/q.SRC).read_bytes()
    assert delta(old)==raw and q.git("rev-parse","HEAD:"+q.SRC)==q.blob(raw)==PIN
    (out/"base.wat").write_bytes(old)
    result = d.probe(out,raw,pair(raw.decode()),run)
    regress(out,raw.decode(),run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=19,base=BASE,alias_comprobados=4320,centinelas_alias=2,ordenes=741)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
