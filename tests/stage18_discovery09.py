#!/usr/bin/env python3
"""DISCOVERY09. Distinguir posiciones de vertido e identificadores físicos."""
import json
import os
from pathlib import Path
import sys
from itertools import permutations
import stage17_patch08 as p
from stage17_patch08 import q

BASE = "c1243cce65dc5a92a2bb8e1de6365e9cf14f2d8b"
PIN = "aca65954666695b0c028c8f0b322f47a38eb0503"
PINS = {**p.d.PINS,**p.PINS,
        "tests/stage17_patch08.py":"13b5a7e69c9a9a04beba3a5f60643e67e8a767a7",
        "artifacts/stage17-patch08-acceptance-20261212.md":"2e4ce40b1ad5f16a35ff7f03117d3d37c8bc7469"}
FIX = "artifacts/stage18-discovery09-expected-20261212.json"
GUARDS = [28668,29056,29180,29568,30204,30592,30716,30744,30872]
M = (1<<127)-1
BOWLS = [101,131,179,191,229,269]
STONES = [17,29,43]
DECL = "(local $pos i32) (local $id i32)"
READ = "(local.set $id (call $order_id (local.get $pos)))"
FIXED = "(local.set $id (local.get $pos))"


def oracle():
    rows = []
    for drop,order in enumerate(permutations(range(1,7)),1):
        i = (drop-1)%46+1
        def pours(ids):
            return [1+(drop**2+a*BOWLS[k-1]+b*i-1)%M
                    for a,b,k in zip(STONES,(3,5,7),ids)]
        rows.append([drop,i,int("".join(map(str,order))),pours(order),pours([1,2,3])])
    assert sum(a!=b for _,_,_,a,b in rows)==714
    assert sum(x!=y for _,_,_,a,b in rows for x,y in zip(a,b))==1800
    return rows


def block(text):
    body = text.split("  (func $apply_drops\n",1)[1]
    start = body.index("      ;; vertidos ")
    end = body.index("      (local.set $pos (i32.const 1))\n      (block $sd",start)
    return body[start:end]


def actual_legacy(text):
    actual = block(text)
    assert actual.count(READ)==1
    return actual,actual.replace(READ,FIXED)


def const(x):
    return f"(i32.const {x})"


def ensure(a,b):
    return f"(if (i32.ne {a} {b}) (then unreachable))"


def prepare(text,actual,legacy):
    rows = oracle()
    assert json.loads((q.ROOT/FIX).read_bytes())==rows
    code = [p.d.helpers()]
    # Ambas rutas reciben la misma gota y la misma copia de los seis cuencos.
    for name,loop in [("actual",actual),("fijo",legacy)]:
        code.append(f"  (func $qa09_{name} (param $i i32) {DECL}\n"+loop+"  )")
    body = ["(call $init_m)"]
    body += [f"(i32.store {const(a)} {const(a+700000)})" for a in GUARDS]
    body += ["(call $from_u64 (call $drop (local.get $i)) (i64.extend_i32_u (local.get $v)))"]
    for j,v in enumerate(STONES,1):
        body.append(f"(call $from_u64 (call $stone (local.get $i) {const(j)}) (i64.const {v}))")
    for j,v in enumerate(BOWLS,1):
        body.append(f"(call $from_u64 (call $bowl {const(j)}) (i64.const {v}))")
    body.extend(["(call $order_from_drop (call $drop (local.get $i)))","(call $copy_bowls_to_old)",
                 "(call $qa08_codigo)"])
    for name in ("actual","fijo"):
        # Sembrar también las posiciones que deben terminar en cero exacto.
        for j in range(1,7):
            body.append(f"(call $from_u64 (call $pour {const(j)}) (i64.const 999999))")
        body.append(f"(call $qa09_{name} (local.get $i))")
        for j in range(1,7):
            a = 30208+64*(j-1)
            body.append(ensure(f"(i32.load {const(a)})",const(int(j<=3))))
            if j<=3:
                body.append(f"(i32.load {const(a+4)})")
        for base in (28672,29184):
            for j,v in enumerate(BOWLS):
                body += [ensure(f"(i32.load {const(base+j*64)})",const(1)),
                         ensure(f"(i32.load {const(base+j*64+4)})",const(v))]
        body += [ensure(f"(i32.load {const(a)})",const(a+700000)) for a in GUARDS]
        body += [ensure("(call $len (call $drop (local.get $i)))",const(1)),
                 ensure("(call $limb (call $drop (local.get $i)) (i32.const 0))","(local.get $v)")]
        for j,v in enumerate(STONES,1):
            stone = f"(call $stone (local.get $i) {const(j)})"
            body += [ensure(f"(call $len {stone})",const(1)),ensure(f"(call $limb {stone} (i32.const 0))",const(v))]
    body.append("(call $qa08_codigo)")
    code.append("  (func $qa09_caso (param $v i32) (param $i i32) (result "+" ".join(["i32"]*8)+")\n    "+
                "\n    ".join(body)+")")
    expected = {}
    for j in range(0,len(rows),10):
        name = f"vertidos_{j:03}"
        cases = rows[j:j+10]
        expected[name] = [n for _,_,order,a,b in cases for n in [order,*a,*b,order]]
        calls = [f"(call $qa09_caso {const(x)} {const(i)})" for x,i,_,_,_ in cases]
        code.append(f'  (func (export "{name}") (result '+" ".join(["i32"]*len(expected[name]))+")\n    "+
                    "\n    ".join(calls)+")")
    return q.overlay(text,code),expected


def probe(out,raw,pair,run):
    wat,expected = prepare(raw.decode(),*pair)
    (out/"dut.wat").write_bytes(raw)
    (out/"sonda.wat").write_text(wat,encoding="utf-8")
    (out/"esperado.json").write_bytes((q.ROOT/FIX).read_bytes())
    for name in ("dut","sonda"):
        run("compilar-"+name,["wat2wasm",str(out/(name+".wat")),"-o",str(out/(name+".wasm"))])
        run("validar-"+name,["wasm-validate",str(out/(name+".wasm"))])
    for name,values in expected.items():
        run(name,["wasmkit","run",str(out/"sonda.wasm"),name],values)
    return dict(head=os.environ["GITHUB_SHA"],blob=q.blob(raw),permutaciones=720,
                divergencias_de_orden=714,controles=6,vertidos_distintos=1800,
                vertidos_iguales=360,centinelas=9,ceros_por_ruta=2160,
                fuentes=56,registros=56,native="PASS",aceptacion="PENDIENTE")


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run = q.locks(out,BASE)
    q.check(q.ROOT,q.SRC,PIN,BASE)
    assert q.git("rev-parse","HEAD:"+FIX)==q.blob((q.ROOT/FIX).read_bytes())
    raw = (q.ROOT/q.SRC).read_bytes()
    result = probe(out,raw,actual_legacy(raw.decode()),run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=18,base=BASE,divergencia="RED_RECONSTRUIDO")
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
