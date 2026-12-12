#!/usr/bin/env python3
"""DISCOVERY08. Contrastar todos los rangos con enumeración lexicográfica."""
from itertools import permutations
from pathlib import Path
import hashlib
import json
import os
import sys
import stage14_discovery07 as q

BASE = "7ea494f4123855a4978e3be4e9ecc406472ef8e1"
PIN = "7da1cc7dadc220440c128c67f3a576a51467be28"
FIX = "artifacts/stage16-discovery08-expected-20261212.json"
PINS = {
    "tests/stage14_discovery07.py": "2385df09d6307b7e1a9d562ea41d9bd4bb3c8426",
    "tests/stage15_patch07.py": "1e735d507797d895e2b525a606205ce5f524d9ec",
    "tests/regresiones_motor.py": "1b6b7dfa9da26be477a66e03a88bb96d29d8707e",
    "artifacts/stage15-patch07-acceptance-20261212.md": "045fe5f16a3a790d3aba894a3e798458798afd11",
}
GUARDS = [30716,30744,30784,30804,30844,30872]
M = (1 << 127)-1


def oracle():
    orders = [int("".join(p)) for p in permutations("123456")]
    assert len(set(orders)) == 720
    inputs = list(range(1,721))+[721,1439,1440,1441]
    for bit in (30,60,90,120):
        inputs.extend([2**bit-1,2**bit,2**bit+1])
    inputs.extend([M-M%720-1,M-M%720,M-M%720+1,M-1,M])
    assert len(set(inputs)) == 741 and max(inputs)==M and min(inputs)==1
    return [[str(x),orders[(x-1)%720],orders[1+(x-1)%720] if x%720 else None] for x in inputs]


def reconstructed(text):
    a = text.index("  (func $order_from_rank ")
    b = text.index("  (func $order_from_drop ",a)
    legacy = text[a:b]
    expr = "(i32.sub (local.get $rank) (i32.const 1))"
    assert legacy.count(expr) == 1
    old = legacy.replace(expr,"(local.get $rank)").replace("$order_from_rank","$qa08_unrank0")
    # Para pasar un rango en base uno por la ruta errónea basta conservar el
    # cálculo original y cambiar su destinatario. Nunca se invoca el rango 720.
    caller = text[b:text.index("  (func $wrap6 ",b)]
    assert caller.count("(call $order_from_rank (local.get $n))") == 1
    caller = caller.replace("$order_from_drop (param $r i32)","$qa08_directo (param $r i32) (result i32)")
    caller = caller.replace("(call $order_from_rank (local.get $n))",
        "(if (i32.ge_u (local.get $n) (i32.const 720)) (then (return (i32.const 0))))\n"
        "    (call $qa08_unrank0 (local.get $n)) (call $qa08_codigo)")
    return old+caller


def helpers():
    code = "(i32.const 0)"
    body = []
    for i in range(6):
        x = f"(i32.load (i32.const {30720+4*i}))"
        body.append(f"(if (i32.gt_u (i32.sub {x} (i32.const 1)) (i32.const 5)) (then unreachable))")
        code = f"(i32.add (i32.mul {code} (i32.const 10)) {x})"
    return """  (func $qa08_codigo (result i32)
    """+"\n    ".join(body+[code])+")"


def matrix():
    rows = oracle()
    assert json.loads((q.ROOT/FIX).read_bytes()) == rows
    return rows


def prepare(source, legacy):
    rows = matrix()
    functions = [helpers(),legacy]
    expected = {}
    for first in range(0,len(rows),30):
        label = f"orden_{first:03}"
        body = [f"(i32.store (i32.const {p}) (i32.const {p+600000}))" for p in GUARDS]
        values = []
        for x,actual,direct in rows[first:first+30]:
            n = int(x)
            words = [(n.bit_length()+29)//30]+[(n>>j)&((1<<30)-1) for j in range(0,150,30)]
            for j,w in enumerate(words):
                body.append(f"(i32.store (i32.const {25600+4*j}) (i32.const {w}))")
            body += ["(call $order_from_drop (i32.const 25600))","(call $qa08_codigo)",
                     "(call $qa08_directo (i32.const 25600))"]
            values.extend([actual,direct or 0])
            for j,w in enumerate(words):
                body.append(f"(if (i32.ne (i32.load (i32.const {25600+4*j})) (i32.const {w})) (then unreachable))")
        values += [p+600000 for p in GUARDS]
        body += [f"(i32.load (i32.const {p}))" for p in GUARDS]
        expected[label] = values
        functions.append(f'  (func (export "{label}") (result '+" ".join(["i32"]*len(values))+")\n    "+
                         "\n    ".join(body)+")")
    return q.overlay(source,functions),expected


def probe(out,raw,legacy,run):
    instrumented,expected = prepare(raw.decode(),legacy)
    (out/"dut.wat").write_bytes(raw)
    (out/"sonda.wat").write_text(instrumented,encoding="utf-8")
    (out/"esperado.json").write_bytes((q.ROOT/FIX).read_bytes())
    for name in ("dut","sonda"):
        run("compilar-"+name,["wat2wasm",str(out/(name+".wat")),"-o",str(out/(name+".wasm"))])
        run("validar-"+name,["wasm-validate",str(out/(name+".wasm"))])
    for name,values in expected.items():
        run(name,["wasmkit","run",str(out/"sonda.wasm"),name],values)
    rows = matrix()
    rejected = sum(r[2] is None for r in rows)
    assert all(r[1]!=r[2] for r in rows)
    return dict(head=os.environ["GITHUB_SHA"],blob=q.blob(raw),sha256=hashlib.sha256(raw).hexdigest(),
                correctas=len(rows),desplazadas=len(rows)-rejected,fuera_de_dominio=rejected,
                grupos=len(expected),centinelas_por_grupo=len(GUARDS),fuentes=56,registros=56,
                native="PASS",aceptacion="PENDIENTE")


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for p,h in PINS.items():
        q.check(q.ROOT,p,h,BASE)
    run = q.locks(out,BASE)
    q.check(q.ROOT,q.SRC,PIN,BASE)
    assert q.git("rev-parse","HEAD:"+FIX) == q.blob((q.ROOT/FIX).read_bytes())
    raw = (q.ROOT/q.SRC).read_bytes()
    result = probe(out,raw,reconstructed(raw.decode()),run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=16,base=BASE,divergencia="RED_RECONSTRUIDO")
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
