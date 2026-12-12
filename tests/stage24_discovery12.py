#!/usr/bin/env python3
"""DISCOVERY12. Sucesor circular por orden capturado frente al nombre fijo."""
from itertools import permutations
import json
import os
from pathlib import Path
import sys
import stage23_patch11 as p
from stage23_patch11 import d,q

BASE="23f1d75eade6bb18dc4fae9194237e222b3f6020"
PIN="821283f562204aa1dfac31f067b55ef823326526"
PINS={**p.PINS,
      "tests/stage23_patch11.py":"512090dd1cd5c0adcb38f1e3fc05bfd66a8f0a83",
      "artifacts/stage23-patch11-acceptance-20261212.md":"9fa8a3e7d6d72dfc28e65e957e22696483a73ec4"}
FIX="artifacts/stage24-discovery12-expected-20261212.json"
LEGACY="""  (func $qa12_fijo (param $id i32) (result i32)
    (if (result i32) (i32.eq (local.get $id) (i32.const 6))
      (then (i32.const 1)) (else (i32.add (local.get $id) (i32.const 1)))))
"""
GUARDS=[28668,29056,30716,30744,30780,30808,30844,30872]
BOWLS=[101,131,179,191,229,269]
SEALS=[1,11,12,1,11,12]


def oracle():
    rows=[]
    for n,order in enumerate(permutations(range(1,7)),1):
        successors=dict(zip(order,order[1:]+order[:1]))
        vals=[]
        for k,seal in enumerate(SEALS,1):
            other=successors[k]
            first=d.SAVE((BOWLS[k-1]+seal+181)**2+179*BOWLS[other-1]+seal)
            number=d.SAVE((first+seal+194)**2+193*first+197*BOWLS[-1])
            vals.extend([other,k%6+1,first,number%2])
        rows.append([n,vals])
    assert sum(a==b for _,v in rows for a,b in zip(v[::4],v[1::4]))==864
    return rows


def prepare(source,legacy,callee):
    rows=oracle()
    assert rows==json.loads((q.ROOT/FIX).read_bytes())
    functions=[legacy]
    body=["(call $init_m)","(global.set $order46Ready (i32.const 0))"]
    for addr in GUARDS:
        body.append(f"(i32.store (i32.const {addr}) (i32.const {addr+910000}))")
    for i,v in enumerate(BOWLS,1):
        body.append(f"(call $from_u64 (call $bowl (i32.const {i})) (i64.const {v}))")
    body+=["(call $from_u64 (call $drop (i32.const 46)) (i64.extend_i32_u (local.get $n)))",
           "(call $order_from_drop (call $drop (i32.const 46)))",
           "(if (i32.eqz (call $tryOrderAt46Latch (i32.const 46))) (then unreachable))"]
    # Alterar el orden mutable y exigir que la consulta siga usando la captura.
    for j in range(6):
        body.append(f"(i32.store (i32.const {30720+4*j}) (i32.const {6-j}))")
    for k,seal in enumerate(SEALS,1):
        body += [f"(call $next46 (i32.const {k}))",f"(call {callee} (i32.const {k}))",
                 f"(local.set $dir (call $ask (i32.const {k}) (i32.const {seal}) (global.get $TMP4)))",
                 "(if (i32.ne (call $len (global.get $TMP4)) (i32.const 1)) (then unreachable))",
                 "(call $limb (global.get $TMP4) (i32.const 0))",
                 "(if (i32.ne (i32.mul (local.get $dir) (local.get $dir)) (i32.const 1)) (then unreachable))",
                 "(i32.eq (local.get $dir) (i32.const 1))"]
    for addr in GUARDS:
        body.append(f"(if (i32.ne (i32.load (i32.const {addr})) (i32.const {addr+910000})) (then unreachable))")
    for j,v in enumerate(BOWLS):
        body+=d.d.guard(f"(i32.const {28672+64*j})",v)
    functions.append("  (func $qa12_orden (param $n i32) (result "+" ".join(["i32"]*24)+") (local $dir i32)\n    "+
                     "\n    ".join(body)+")")
    expected={}
    for i in range(0,720,4):
        name=f"sucesor_{i:03}"
        expected[name]=[v for _,vals in rows[i:i+4] for v in vals]
        calls=[f"(call $qa12_orden (i32.const {n}))" for n,_ in rows[i:i+4]]
        functions.append(f'  (func (export "{name}") (result '+" ".join(["i32"]*len(expected[name]))+")\n    "+
                         "\n    ".join(calls)+")")
    return q.overlay(source,functions),expected


def probe(out,raw,legacy,callee,run):
    wat,values=prepare(raw.decode(),legacy,callee)
    (out/"dut.wat").write_bytes(raw)
    (out/"sonda.wat").write_text(wat,encoding="utf-8")
    (out/"esperado.json").write_bytes((q.ROOT/FIX).read_bytes())
    for name in ("dut","sonda"):
        run("compilar-"+name,["wat2wasm",str(out/(name+".wat")),"-o",str(out/(name+".wasm"))])
        run("validar-"+name,["wasm-validate",str(out/(name+".wasm"))])
    for name,want in values.items():
        run(name,["wasmkit","run",str(out/"sonda.wasm"),name],want)
    return dict(head=os.environ["GITHUB_SHA"],blob=q.blob(raw),ordenes=720,sucesores=4320,
                controles=864,divergencias=3456,cierres_circulares=720,
                primeras_respuestas=4320,direcciones=4320,centinelas=8,
                fuentes=56,registros=56,native="PASS",aceptacion="PENDIENTE")


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    q.check(q.ROOT,q.SRC,PIN,BASE)
    assert q.git("rev-parse","HEAD:"+FIX)==q.blob((q.ROOT/FIX).read_bytes())
    raw=(q.ROOT/q.SRC).read_bytes()
    result=probe(out,raw,LEGACY,"$qa12_fijo",run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=24,base=BASE,divergencia="RED_RECONSTRUIDO")
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
