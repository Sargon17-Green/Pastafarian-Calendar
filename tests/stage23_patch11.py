#!/usr/bin/env python3
"""PATCH11. Una captura de la ronda 46 por ciclo de salsa."""
import json
import subprocess
import sys
from pathlib import Path
import stage22_discovery11 as d
from stage22_discovery11 import p,q

BASE="ea4ea3dbc8cc88899fb52a039886e5320bf55e85"
PIN="821283f562204aa1dfac31f067b55ef823326526"
PINS={**d.PINS,
      "tests/stage22_discovery11.py":"cd25ee226dbdedf66a4030a4ae4514bcbe1bd25b",
      d.FIX:"e6d3724a17cc25569f962a72f4df388baf35024c",
      "artifacts/stage22-discovery11-acceptance-20261212.md":"dd134d3d1b32688a9ea33183124d41485d8de65d"}
LATCH="""  ;; PATCH11: el orden de trabajo se sobrescribe en cada removido posterior.
  ;; Una sola captura por ciclo conserva los seis identificadores de la gota 46.
  (global $order46Ready (mut i32) (i32.const 0))

  (func $tryOrderAt46Latch (param $i i32) (result i32)
    (local $pos i32) (local $id i32) (local $mask i32)
    (if (global.get $order46Ready) (then (return (i32.const 0))))
    (if (i32.ne (local.get $i) (i32.const 46)) (then (return (i32.const 0))))
    (local.set $pos (i32.const 1))
    (loop $check
      (local.set $id (call $order_id (local.get $pos)))
      (if (i32.gt_u (i32.sub (local.get $id) (i32.const 1)) (i32.const 5)) (then (return (i32.const 0))))
      (local.set $mask (i32.or (local.get $mask) (i32.shl (i32.const 1) (local.get $id))))
      (local.set $pos (i32.add (local.get $pos) (i32.const 1)))
      (br_if $check (i32.le_u (local.get $pos) (i32.const 6))))
    (if (i32.ne (local.get $mask) (i32.const 126)) (then (return (i32.const 0))))
    (local.set $pos (i32.const 1))
    (loop $capture
      (i32.store (i32.add (global.get $ORDER46) (i32.mul (i32.sub (local.get $pos) (i32.const 1)) (i32.const 4)))
                 (call $order_id (local.get $pos)))
      (local.set $pos (i32.add (local.get $pos) (i32.const 1)))
      (br_if $capture (i32.le_u (local.get $pos) (i32.const 6))))
    (global.set $order46Ready (i32.const 1))
    (i32.const 1))

"""
CALL="""      (if (i32.eq (local.get $i) (i32.const 46))
        (then (if (i32.eqz (call $tryOrderAt46Latch (local.get $i))) (then unreachable))))
"""
REQUIRE="    (if (i32.eqz (global.get $order46Ready)) (then unreachable))\n"


def delta(old):
    assert q.blob(old)==d.PIN
    text=old.decode()
    a=text.index("  (func $apply_drops\n")
    b=text.index("    (local.set $i (i32.const 1))",a)
    c=text.index("      (if (i32.eq (local.get $i) (i32.const 46))",b)
    e=text.index("      (local.set $i (i32.add",c)
    f=text.index("    (local.set $stir (i32.const 1))",e)
    g=text.index("    (local.set $p (i32.const 0))",text.index("  (func $next46 ",f))
    reset="    (global.set $order46Ready (i32.const 0))\n"
    new=text[:a]+LATCH+text[a:b]+reset+text[b:c]+CALL+text[e:f]+REQUIRE+text[f:g]+REQUIRE+text[g:]
    assert new.count(REQUIRE)==2 and new.count(reset)==1
    assert new.count("(i32.store (i32.add (global.get $ORDER46)")==1
    assert new.replace(LATCH,"").replace(reset,"").replace(REQUIRE,"").replace(CALL,text[c:e])==text
    return new.encode()


def test_latch(out,source,run):
    # Marcas en las seis palabras antes de una petición inválida.
    body=[]
    want=[]
    for j in range(6):
        body.append(f"(i32.store (i32.const {30784+4*j}) (i32.const {70+j}))")
    def read_attempt(index,expected):
        body.append(f"(call $tryOrderAt46Latch (i32.const {index}))")
        body.append("(global.get $order46Ready)")
        body.extend(f"(i32.load (i32.const {30784+4*j}))" for j in range(6))
        want.extend(expected)
    def set_order(order):
        body.extend(f"(i32.store (i32.const {30720+4*j}) (i32.const {v}))" for j,v in enumerate(order))
    valid=[6,5,4,3,2,1]
    set_order(valid)
    for i in (0,45,47):
        read_attempt(i,[0,0]+list(range(70,76)))
    for v in (0,7,3):
        set_order([v,2,3,4,5,6])
        read_attempt(46,[0,0]+list(range(70,76)))
    set_order(valid)
    read_attempt(46,[1,1]+valid)
    set_order(range(1,7))
    read_attempt(46,[0,1]+valid)
    body.append("(call $init_m)")
    # Dos aplicaciones completas en la misma instancia, sin reinicio manual.
    for row in d.matrix()[:2]:
        for j,v in enumerate(row["cuentas"]):
            body+=d.d.put(f"(i32.const {24576+64*j})",v)
        body+=["(call $build_stones)","(call $build_hidden)","(call $build_visible)",
               "(call $initial_bowls)","(call $apply_drops)","(call $post_stir12)"]
        read_attempt(46,[0,1]+list(map(int,str(row["orden46"]))))
    wat=q.overlay(source,['  (func (export "captura") (result '+" ".join(["i32"]*len(want))+")\n    "+"\n    ".join(body)+")"])
    (out/"captura.wat").write_text(wat,encoding="utf-8")
    wasm=str(out/"captura.wasm")
    run("compilar-captura",["wat2wasm",str(out/"captura.wat"),"-o",wasm])
    run("validar-captura",["wasm-validate",wasm])
    run("captura",["wasmkit","run",wasm,"captura"],want)


def regress(out,source,run):
    folder=out/"rondas"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    wat,values=p.d.prepare(source,p.pair(source))
    (folder/"sonda.wat").write_text(wat,encoding="utf-8")
    (folder/"esperado.json").write_bytes((q.ROOT/p.d.FIX).read_bytes())
    wasm=str(folder/"sonda.wasm")
    run("compilar",["wat2wasm",str(folder/"sonda.wat"),"-o",wasm])
    run("validar",["wasm-validate",wasm])
    for name,want in values.items():
        run(name,["wasmkit","run",wasm,name],want)
    p.validation(folder,source,run)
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
    result=d.probe(out,raw,run)
    test_latch(out,raw.decode(),run)
    regress(out,raw.decode(),run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=23,base=BASE,controles_captura=10,ciclos_consecutivos=2)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
