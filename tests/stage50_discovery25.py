#!/usr/bin/env python3
"""DISCOVERY25: contrastar la estimación contigua reconstruida con el resolvedor real."""
from bisect import bisect_left, bisect_right
from pathlib import Path
import hashlib
import json
import os
import sys
import stage49_patch24 as p
from stage49_patch24 import q

BASE="6e652e48944d9d28a97521619dd794776af858bd"
PIN="986fedf5b1bc17ee5634e193e6fe7eacd2d69515"
FIX="artifacts/stage50-discovery25-expected-20261213.json"
PINS={**p.PINS,
      "tests/stage49_patch24.py":"af0473aa7200af0e4251036f66aac2556bbeaafc",
      "artifacts/stage49-patch24-acceptance-20261213.md":"7c6ad20a1631a493cb22dd455a4ccb315280e38b"}
LEGACY="""  ;; Reconstrucción fiel de la estimación anterior, solo en la sonda.
  (func $qa50_oldContiguousMonthDayGuess (param $t i32) (param $first i32) (result i32)
    (if (i32.lt_s (call $w_cmp (local.get $t) (local.get $first)) (i32.const 0)) (then unreachable))
    (i32.add (call $w_diff_small_owned (local.get $t) (local.get $first)) (i32.const 1)))"""
def ci(x): return f"(i32.const {x})"
def wide(x): return f"(call $w_from_i64 (i64.const {x}))"
def store(a,v): return f"(i32.store {ci(a)} {ci(v)})"
def load(a): return f"(i32.load {ci(a)})"
def check(a,v): return f"(if (i32.ne {load(a)} {ci(v)}) (then unreachable))"
def eq(a,b): return f"(i32.eq {a} {b})"

def oracle(f):
    lengths=f["lengths"]
    k=len(lengths)
    L=sum(lengths)
    if f["modo"]=="bloques":
        word=[i for i,l in enumerate(lengths,1) for _ in range(l)]
    else:
        word=list(range(1,k+1))
        word += [i for r in range(max(lengths)-2) for i,l in enumerate(lengths,1) if r<l-2]
        word += list(range(1,k+1))
    assert len(word)==L and 252<=L<=5778 and 3<=k<=47
    positions=[[i for i,x in enumerate(word,1) if x==j] for j in range(1,k+1)]
    assert list(map(len,positions))==lengths and all(4<=x<=123 for x in lengths)
    assert [x[0] for x in positions]==sorted(x[0] for x in positions)
    assert [x[-1] for x in positions]==sorted(x[-1] for x in positions)
    gates=[i*L//6 for i in range(7)]
    assert f["gates"]==gates
    if L==252:
        offsets=list(range(1,L+1))
    else:
        anchors=gates+[L//2]+[v for a in positions for v in (a[0],a[-1])]
        offsets=sorted(set(range(1,13))|set(range(L-11,L+1))|
                       {x+d for x in anchors for d in (-1,0,1) if 1<=x+d<=L})
    result=[]
    for t in offsets:
        c=bisect_left(gates,t)-1
        month=word[t-1]
        result.append([t,1,17-c,t-gates[c],48-month,bisect_right(positions[month-1],t)])
    assert result==f["expected"]
    return word,result

def prepare(source,fixtures):
    assert "$oldContiguousMonthDayGuess" not in source
    assert source.count("(func $resolve_year_structure_wide")==1
    functions=[LEGACY]
    expected={}
    for i,f in enumerate(fixtures):
        word,rows=oracle(f)
        L=len(word)
        k=len(f["lengths"])
        opening=int(f["open"])
        year=int(f["year"])
        assert -(1<<63)<=opening<opening+L<1<<63
        arrays={180352:f["lengths"],46001000:list(range(17,11,-1)),
                46002000:[48-j for j in range(1,k+1)],46003000:[1]*6,
                46003400:f["gates"],49000000:word,
                46100000:[6,46003000,46001000,k,180352,49000000,46002000,6,L,0]}
        cells={a+4*j:v for a,vs in arrays.items() for j,v in enumerate(vs)}
        guards=[48999996,49000000+4*L,46000996,46001024,46001996,46002000+4*k,
                46002996,46003024,46003396,46003428,46100040,46100096,46100120]
        assert not set(guards)&set(cells)
        cells.update({a:1234567+j for j,a in enumerate(guards)})
        pre=[store(a,v) for a,v in cells.items()]
        pre += [f"(global.set $s_MONTH_COUNT {ci(k)})",
                f"(global.set $s_YEAR_LENGTH {ci(L)})",
                "(if (i32.eqz (call $s_validate_structure (global.get $s_STRUCTURE))) (then unreachable))",
                f"(call $year_new {wide(year)} {wide(0)} {wide(6)} {wide(opening)} {wide(opening+L)})"]
        functions.append(f"  (func $qa50_prepare_{i} (result i32)\n    "+"\n    ".join(pre)+")")
        functions.append(f"  (func $qa50_check_{i} (result i32)\n    "+
                         "\n    ".join([check(a,v) for a,v in cells.items()]+[
                         "(call $s_validate_structure (global.get $s_STRUCTURE))"])+")")
        for start in range(0,len(rows),32):
            name=f"casos_{i}_{start:04}"
            body=[f"(local.set $y (call $qa50_prepare_{i}))",
                  f"(local.set $c {wide(opening)})",
                  f"(local.set $first {wide(opening+1)})",
                  "(call $cachePutWithGuard (local.get $y) (local.get $c) (global.get $s_STRUCTURE))",
                  eq("(call $cacheGetWithActionGuard (local.get $y) (local.get $c))","(global.get $s_STRUCTURE)")]
            want=[1]
            for r in rows[start:start+32]:
                t=r[0]
                body += [f"(local.set $t {wide(opening+t)})",
                         "(call $qa50_oldContiguousMonthDayGuess (local.get $t) (local.get $first))",
                         "(local.set $r (call $resolve_year_structure_wide (local.get $c) (local.get $t) (local.get $y)))",
                         eq("(i32.load (local.get $r))","(call $year_number (local.get $y))")]
                body += [f"(i32.load offset={j} (local.get $r))" for j in (4,8,12,16)]
                body += ["(if (i32.ne (local.get $r) (global.get $s_RESULT_RECORD)) (then unreachable))"]
                want+=r
            body += [f"(call $qa50_check_{i})"]
            want += [1]
            functions.append(f'  (func (export "{name}") (result '+" ".join(["i32"]*len(want))+")\n    "+
                             "(local $y i32) (local $c i32) (local $first i32) (local $t i32) (local $r i32)\n    "+
                             "\n    ".join(body)+")")
            expected[name]=want
    return q.overlay(source,functions),expected

def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    q.check(q.ROOT,q.SRC,PIN,BASE)
    raw=(q.ROOT/q.SRC).read_bytes()
    f=(q.ROOT/FIX).read_bytes()
    assert q.git("rev-parse","HEAD:"+FIX)==q.blob(f)
    fixtures=json.loads(f)
    wat,want=prepare(raw.decode(),fixtures)
    (out/"dut.wat").write_bytes(raw)
    (out/"sonda.wat").write_text(wat,encoding="utf-8")
    (out/"matriz25.json").write_bytes(f)
    (out/"esperado.json").write_text(json.dumps(want,indent=2)+"\n")
    for name in ("dut","sonda"):
        run("compilar-"+name,["wat2wasm",str(out/(name+".wat")),"-o",str(out/(name+".wasm"))])
        run("validar-"+name,["wasm-validate",str(out/(name+".wasm"))])
    for name,values in want.items():
        run(name,["wasmkit","run",str(out/"sonda.wasm"),name],values)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    rows=[r for item in fixtures for r in item["expected"]]
    divergent=sum(r[0]!=r[-1] for r in rows)
    assert 0<divergent<len(rows)
    summary=dict(etapa=50,head=os.environ["GITHUB_SHA"],base=BASE,blob=PIN,
                 sha256=hashlib.sha256(raw).hexdigest(),casos=len(rows),divergentes=divergent,
                 coincidencias=len(rows)-divergent,grupos=len(want),fuentes=56,registros=56,
                 native="PASS",divergencia="RED_RECONSTRUIDO",aceptacion="PENDIENTE")
    (out/"resumen.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary),flush=True)

if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
