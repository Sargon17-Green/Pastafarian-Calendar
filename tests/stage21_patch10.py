#!/usr/bin/env python3
"""PATCH10. Vistas disjuntas y validación previa a la confirmación."""
import json
from pathlib import Path
import subprocess
import sys
import stage20_discovery10 as d
from stage20_discovery10 import p,q

BASE = "5b94d25202971b1117bcf62df18a0dfc3cebcb25"
PIN = "e0cc499bffd7f1e847757a5f99e51049d7b5c84d"
PINS = {**d.PINS,
        "tests/stage20_discovery10.py":"0cd17e2b546bbd9689ae4a504cc7b0a042b1c4b6",
        d.FIX:"17d8ae67a5aec2beff2fa85829a40056d2602f80",
        "artifacts/stage20-discovery10-acceptance-20261212.md":"e30039a474ed9d8ae5408b17f21688f38aacd90f"}
BEGIN = "      (call $beginShadowBowls)\n"
COMMIT = "      (call $commit_next_bowls)\n"
VIEWS = "(global.get $OLD_BOWLS) (global.get $NEXT_BOWLS)"
SHARED = "(global.get $BOWLS) (global.get $BOWLS)"
VALIDATE = "      (if (i32.eqz (call $pendingComplete (local.get $written))) (then unreachable))\n"
MANAGER = """  ;; PATCH10: la escritura inmediata contamina el vecino siguiente. Se conserva
  ;; el cálculo de legado. Las vistas separan lo que se lee de lo que se escribe.
  (func $legacyBowlAt (param $base i32) (param $id i32) (result i32)
    (if (i32.gt_u (i32.sub (local.get $id) (i32.const 1)) (i32.const 5)) (then unreachable))
    (call $addr (local.get $base) (i32.sub (local.get $id) (i32.const 1))))

  (func $beginShadowBowls (local $id i32)
    (call $copy_bowls_to_old)
    (local.set $id (i32.const 1))
    (loop $clone
      (call $copy_r (call $next_bowl (local.get $id)) (call $old_bowl (local.get $id)))
      (local.set $id (i32.add (local.get $id) (i32.const 1)))
      (br_if $clone (i32.le_u (local.get $id) (i32.const 6)))))

  (func $pendingComplete (param $written i32) (result i32)
    (local $id i32) (local $p i32) (local $j i32)
    (if (i32.ne (local.get $written) (i32.const 126)) (then (return (i32.const 0))))
    (local.set $id (i32.const 1))
    (loop $validate
      (local.set $p (call $next_bowl (local.get $id)))
      (local.set $j (call $len (local.get $p)))
      (if (i32.gt_u (i32.sub (local.get $j) (i32.const 1)) (i32.const 4)) (then (return (i32.const 0))))
      (if (i32.eqz (call $limb (local.get $p) (i32.sub (local.get $j) (i32.const 1)))) (then (return (i32.const 0))))
      (loop $check
        (local.set $j (i32.sub (local.get $j) (i32.const 1)))
        (if (i32.ge_u (call $limb (local.get $p) (local.get $j)) (i32.const 1073741824)) (then (return (i32.const 0))))
        (br_if $check (local.get $j)))
      (if (i32.gt_s (call $cmp (local.get $p) (global.get $M)) (i32.const 0)) (then (return (i32.const 0))))
      (local.set $id (i32.add (local.get $id) (i32.const 1)))
      (br_if $validate (i32.le_u (local.get $id) (i32.const 6))))
    (i32.const 1))

  (func $legacyStirOne (param $vaultOld i32) (param $pending i32)
    (param $i i32) (param $pos i32) (param $id i32) (param $prev i32) (param $next i32) (param $kind i32)
"""
CALL = """        (call $legacyStirOne (global.get $OLD_BOWLS) (global.get $NEXT_BOWLS)
          (local.get $i) (local.get $pos) (local.get $id) (local.get $prev) (local.get $next) (local.get $kind))
        (local.set $written (i32.or (local.get $written) (i32.shl (i32.const 1) (local.get $id))))
"""
INIT = "        (if (i32.eq (local.get $pos) (i32.const 1)) (then (local.set $written (i32.const 0))))\n"


def delta(old):
    assert q.blob(old)==d.PIN
    text = old.decode()
    actual,legacy = d.pair(text)
    first = legacy.index("        (call $copy_r (global.get $TMP2)")
    last = legacy.index("        (local.set $pos (i32.add",first)
    math = legacy[first:last]
    assert math.count("(call $bowl ")==6
    math = math.replace("(call $bowl ","(call $legacyBowlAt (local.get $vaultOld) ",5)
    math = math.replace("(call $bowl ","(call $legacyBowlAt (local.get $pending) ")
    manager = MANAGER+math+"  )\n\n"
    anchor = "  (func $apply_drops\n"
    start = text.index(anchor)
    end = text.index("  (func $post_stir12",start)
    orig = text[start:end]
    loop = legacy[:first]+INIT+CALL+legacy[last:]+VALIDATE+COMMIT
    body = orig.replace(anchor,anchor+"    (local $written i32)\n").replace(
        "      (call $copy_bowls_to_old)\n",BEGIN).replace(actual,loop)
    assert body.count(BEGIN)==body.count(VALIDATE)==body.count(CALL)==1
    result = text[:start]+manager+body+text[end:]
    assert result.replace(manager+body,orig)==text
    return result.encode()


def pair(text):
    snap = d.block(text)
    assert snap.count(VIEWS)==1 and snap.endswith(VALIDATE)
    raw = snap.removesuffix(VALIDATE).replace(VIEWS,SHARED)
    declared = "    (local $written i32)\n"
    return declared+BEGIN+snap+COMMIT,declared+raw


def validation(out,source,run):
    # Comprobar rechazos sin provocar trampas ni escribir en los cuencos reales.
    body = ["(call $init_m)"]
    for i in range(1,7):
        body.append(f"(call $from_u64 (call $bowl (i32.const {i})) (i64.const {i+20}))")
    body.append("(call $beginShadowBowls)")
    body.extend(f"(call $pendingComplete (i32.const {mask}))" for mask in [126,0,127]+[126^(1<<i) for i in range(1,7)])
    want = [1]+[0]*8
    for i in range(1,7):
        target = f"(call $next_bowl (i32.const {i}))"
        for size,top in [(0,0),(6,1),(1,0),(1,1<<30),(5,128)]:
            body += [f"(call $set_len {target} (i32.const {size}))",
                     f"(call $set_limb {target} (i32.const {max(0,size-1)}) (i32.const {top}))",
                     "(call $pendingComplete (i32.const 126))"]
            want.append(0)
        body += [f"(call $copy {target} (global.get $M))","(call $pendingComplete (i32.const 126))"]
        want.append(1)
    for i in range(1,7):
        body += d.guard(f"(call $bowl (i32.const {i}))",i+20)
        body += d.guard(f"(call $old_bowl (i32.const {i}))",i+20)
    wat=q.overlay(source,['  (func (export "validar") (result '+" ".join(["i32"]*len(want))+")\n    "+"\n    ".join(body)+")"])
    (out/"validar.wat").write_text(wat,encoding="utf-8")
    wasm=str(out/"validar.wasm")
    run("compilar-control",["wat2wasm",str(out/"validar.wat"),"-o",wasm])
    run("validar-control",["wasm-validate",wasm])
    run("control",["wasmkit","run",wasm,"validar"],want)


def regress(out,source,run):
    folder=out/"vertidos"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    wat,values=p.d.prepare(source,*p.pair(source))
    (folder/"sonda.wat").write_text(wat,encoding="utf-8")
    (folder/"esperado.json").write_bytes((q.ROOT/p.d.FIX).read_bytes())
    wasm=str(folder/"sonda.wasm")
    run("compilar",["wat2wasm",str(folder/"sonda.wat"),"-o",wasm])
    run("validar",["wasm-validate",wasm])
    for name,want in values.items():
        run(name,["wasmkit","run",wasm,name],want)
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
    result=d.probe(out,raw,pair(raw.decode()),run)
    validation(out,raw.decode(),run)
    regress(out,raw.decode(),run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=21,base=BASE,comprobaciones_previas=45,alias=4320,ordenes=741)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
