#!/usr/bin/env python3
"""PATCH08. Mantener el legado de base cero en las dos rutas de producción."""
import json
from pathlib import Path
import subprocess
import sys
import stage16_discovery08 as d
from stage16_discovery08 import q

BASE = "d82572d80da2ef77234f414f2044f0d8829b6054"
PIN = "aca65954666695b0c028c8f0b322f47a38eb0503"
PINS = {
    "tests/stage16_discovery08.py": "c3026cd7c6d460e9c0c5bc9ff51b2bf3a817786c",
    d.FIX: "2530936d56b20167d9ad340c1243f59eab51d113",
    "artifacts/stage16-discovery08-acceptance-20261212.md": "4a0932867a71cb3c55d52f9e49157d30c423a5ef",
}


def delta(old):
    text = old.decode()
    assert q.blob(old)==d.PIN
    legacy,caller = d.reconstructed(text).split("  (func $qa08_directo ",1)
    old_name,new_name = "$qa08_unrank0","$oldPermutationUnrank0"
    direct = "  (func $qa08_directo "+caller.replace(old_name,new_name)
    legacy = legacy.replace(old_name,new_name)
    a,b = text.index("  (func $order_from_rank "),text.index("  (func $wrap6 ")
    before = text[a:b]
    after = """  ;; PATCH08: el legado solo admite 0..719. Se conserva sin alterar su base.
  ;; Dos celdas privadas entre TMP7 y las instantáneas de las piedras.
  (global $ORDER_UNIT i32 (i32.const 4672))
  (global $ORDER_MINUS1 i32 (i32.const 4736))

"""+legacy+"""  ;; El ordinal normativo se convierte a base cero solo al llamar al legado.
  (func $order_from_drop (param $r i32)
    (local $oneBased i32) (local $legacyRank0 i32)
    (call $from_u64 (global.get $ORDER_UNIT) (i64.const 1))
    (call $sub (global.get $ORDER_MINUS1) (local.get $r) (global.get $ORDER_UNIT))
    (local.set $oneBased (i32.add (call $r_mod_small (global.get $ORDER_MINUS1) (i32.const 720)) (i32.const 1)))
    (local.set $legacyRank0 (i32.sub (local.get $oneBased) (i32.const 1)))
    (call $oldPermutationUnrank0 (local.get $legacyRank0)))

"""
    current = text.replace(before,after,1)
    stir = """      (local.set $orderN (call $r_mod_small (global.get $TMP2) (i32.const 720))) (if (i32.eqz (local.get $orderN)) (then (local.set $orderN (i32.const 720))))
      (call $order_from_rank (local.get $orderN))"""
    replacement = "      (call $order_from_drop (global.get $TMP2))"
    context = "(local $next i32) (local $orderN i32)"
    assert current.count(stir)==current.count(context)==1
    current = current.replace(stir,replacement).replace(context,"(local $next i32)",1)
    assert current.count("(call $order_from_drop ")==2
    assert current.count("(call $oldPermutationUnrank0 ")==1
    assert "$order_from_rank" not in current and "$orderN" not in current
    restored = current.replace(after,before,1).replace(replacement,stir,1)
    restored = restored.replace("(local $prev i32) (local $next i32)\n    (local.set $stir",
                                "(local $prev i32) "+context+"\n    (local.set $stir",1)
    assert restored.encode()==old
    return current.encode(),direct


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for p,h in {**d.PINS,**PINS}.items():
        q.check(q.ROOT,p,h,BASE)
    run = q.locks(out,BASE)
    old = subprocess.check_output(["git","show",BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    raw = (q.ROOT/q.SRC).read_bytes()
    candidate,direct = delta(old)
    assert raw==candidate and q.git("rev-parse","HEAD:"+q.SRC)==q.blob(raw)==PIN
    (out/"base.wat").write_bytes(old)
    result = d.probe(out,raw,direct,run)
    # Verificar también la reserva y las once filas por lectura directa.
    source = raw.decode()
    head,tail = q.loop(source)
    rows = [[0]*5]+q.oracle()
    assert q.table(source)==rows and head.count(q.DIRECT)==1
    wat = q.overlay(source,[q.probe("moliendas",head,tail,32840)])
    (out/"moliendas.wat").write_text(wat,encoding="utf-8")
    wasm = str(out/"moliendas.wasm")
    run("compilar-moliendas",["wat2wasm",str(out/"moliendas.wat"),"-o",wasm])
    run("validar-moliendas",["wasm-validate",wasm])
    run("moliendas",["wasmkit","run",wasm,"moliendas"],q.expected(rows,1))
    import regresiones_motor
    regresiones_motor.ejecutar(out/"regresiones",PIN)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=17,base=BASE,legado="BASE_CERO_CONSERVADO",moliendas=11)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
