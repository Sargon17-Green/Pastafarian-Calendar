#!/usr/bin/env python3
"""DISCOVERY10. Diferencial por cuenco entre escritura inmediata y diferida."""
from itertools import permutations
import json
import os
from pathlib import Path
import sys
import stage19_patch09 as p
from stage19_patch09 import d,q

BASE = "314c304413b3211ba8563281f7c6ddb1a4a7f556"
PIN = "f6f074a6ccf7f3bcfbc83dc1ced761a0050a589a"
PINS = {**p.PINS,
        "tests/stage19_patch09.py":"866adafa1238dbbc774fdf4907e3c7f529c013fc",
        "artifacts/stage19-patch09-acceptance-20261212.md":"04db60d8815d9794579a4fa5da12eef439a016fd"}
FIX = "artifacts/stage20-discovery10-expected-20261212.json"
M = (1<<127)-1
GUARDS = [28668,29056,29180,29568,29692,30080,30204,30592,30908,30936]
DECL = "(local $pos i32) (local $id i32) (local $prev i32) (local $next i32) (local $kind i32)"


def save(x):
    return 1+(x-1)%M


def oracle():
    orders = list(permutations(range(6)))
    rows = []
    for i in range(1,47):
        x = [1,720,721,2**30,2**60,2**90,2**120,M-1,M][i-1] if i<=9 else save(i**31+7919*i)
        order = orders[(x-1)%720]
        bowls = [save((i+2)**(3+j)+j+(M-j if i%2 else 2**(90+j))) for j in range(6)]
        stones = [save((i+3)**(7+j)+17*j) for j in range(5)]
        pours = [save(x*x+a*bowls[k]+b*i) for a,k,b in zip(stones,order,(3,5,7))]+[0]*3
        def stir(immediate):
            dst = bowls.copy()
            source = dst if immediate else bowls
            for pos,k in enumerate(order):
                left,right = source[order[pos-1]],source[order[(pos+1)%6]]
                t = source[k]+2*left+3*right+pours[pos]+x+stones[pos%5]
                dst[k] = save(t*t+5*left*right+i*(pos+1))
            return dst
        actual,legacy = stir(False),stir(True)
        assert [k for k in range(6) if actual[k]==legacy[k]]==[order[0]]
        rows.append(dict(i=i,gota=x,orden=[k+1 for k in order],cuencos=bowls,piedras=stones,
                         vertidos=pours,simultaneo=actual,inmediato=legacy))
    return rows


def block(text):
    s = text.split("  (func $apply_drops\n",1)[1]
    start = s.index("      (local.set $pos (i32.const 1))\n      (block $sd (loop $stir")
    return s[start:s.index("      (call $commit_next_bowls)",start)]


def pair(text):
    actual = block(text)
    assert actual.count("(call $old_bowl ")==5 and actual.count("(call $next_bowl ")==1
    direct = actual.replace("(call $old_bowl ","(call $bowl ").replace("(call $next_bowl ","(call $bowl ")
    return actual+"      (call $commit_next_bowls)\n",direct


def words(x):
    return [(x.bit_length()+29)//30]+[(x>>j)&((1<<30)-1) for j in range(0,150,30)]


def put(pointer,x):
    return [f"(i32.store offset={4*j} {pointer} (i32.const {w}))" for j,w in enumerate(words(x))]


def read(pointer):
    n = f"(i32.load {pointer})"
    return [n]+[f"(if (result i32) (i32.gt_u {n} (i32.const {j})) (then (i32.load offset={4*j+4} {pointer})) (else (i32.const 0)))" for j in range(5)]


def guard(pointer,x):
    return [d.ensure(a,d.const(b)) for a,b in zip(read(pointer),words(x))]


def prepare(source,loops):
    rows = oracle()
    assert rows==json.loads((q.ROOT/FIX).read_bytes())
    functions = []
    for name,loop in zip(["simultaneo","inmediato"],loops):
        functions.append(f"  (func $qa10_{name} (param $i i32) {DECL}\n"+loop+"  )")
    pour = p.INSTALL+d.block(source)
    functions.append("  (func $qa10_vertidos (param $i i32) "+d.DECL+"\n"+pour+"  )")
    expected = {}
    for r in rows:
        i = r["i"]
        label = f"ronda_{i:02}"
        body = ["(call $init_m)"]+[f"(i32.store {d.const(a)} {d.const(a+900000)})" for a in GUARDS]
        x = d.const(25600+64*(i-1))
        body += put(x,r["gota"])
        for j,v in enumerate(r["piedras"]):
            body += put(d.const(8192+64*(5*(i-1)+j)),v)
        body.append(f"(call $order_from_drop {x})")
        values = []
        for mode in ["simultaneo","inmediato"]:
            for j,v in enumerate(r["cuencos"]):
                body += put(d.const(28672+64*j),v)
            body += ["(call $copy_bowls_to_old)",f"(call $qa10_vertidos {d.const(i)})",
                     f"(call $qa10_{mode} {d.const(i)})"]
            for j,v in enumerate(r["cuencos"]):
                body += guard(d.const(29184+64*j),v)
                body += guard(d.const(30208+64*j),r["vertidos"][j])
                body.append(d.ensure(f"(i32.load {d.const(30720+4*j)})",d.const(r["orden"][j])))
                body += read(d.const(28672+64*j))
                values += words(r[mode][j])
            body += guard(x,r["gota"])
            body += [d.ensure(f"(i32.load {d.const(a)})",d.const(a+900000)) for a in GUARDS]
        expected[label] = values
        functions.append(f'  (func (export "{label}") (result '+" ".join(["i32"]*len(values))+")\n    "+
                         "\n    ".join(body)+")")
    return q.overlay(source,functions),expected


def probe(out,raw,loops,run):
    wat,values = prepare(raw.decode(),loops)
    (out/"dut.wat").write_bytes(raw)
    (out/"sonda.wat").write_text(wat,encoding="utf-8")
    (out/"esperado.json").write_bytes((q.ROOT/FIX).read_bytes())
    for name in ("dut","sonda"):
        run("compilar-"+name,["wat2wasm",str(out/(name+".wat")),"-o",str(out/(name+".wasm"))])
        run("validar-"+name,["wasm-validate",str(out/(name+".wasm"))])
    for name,want in values.items():
        run(name,["wasmkit","run",str(out/"sonda.wasm"),name],want)
    return dict(head=os.environ["GITHUB_SHA"],blob=q.blob(raw),rondas=46,
                controles=46,divergencias=230,cuencos_normativos=276,centinelas=10,
                fuentes=56,registros=56,native="PASS",aceptacion="PENDIENTE")


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run = q.locks(out,BASE)
    q.check(q.ROOT,q.SRC,PIN,BASE)
    assert q.git("rev-parse","HEAD:"+FIX)==q.blob((q.ROOT/FIX).read_bytes())
    raw = (q.ROOT/q.SRC).read_bytes()
    result = probe(out,raw,pair(raw.decode()),run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=20,base=BASE,divergencia="RED_RECONSTRUIDO")
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
