#!/usr/bin/env python3
"""DISCOVERY21. Contrastar las composiciones positivas y el filtro de la puerta interior."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage41_patch20 as p
from stage41_patch20 import q

BASE="5e376e134b230b0cd810ca8aed6283a22090a183"
PIN="1c9171c678d3acb7cdaea13831e3b946f05287dc"
PINS={**p.PINS,
      "tests/stage41_patch20.py":"b3fc6fb2fde0184369f1e14f366c2921ea708095",
      "artifacts/stage41-patch20-acceptance-20261212.md":"3897f366feb909a19e3398e187bd426f552e774c"}
FIX="artifacts/stage42-discovery21-expected-20261212.json"
from functools import lru_cache
from itertools import combinations
import stage20_discovery10 as w
LEGACY="""  ;; Partes positivas del legado sin imponer el paso por una puerta interior.
  (func $legacyPositiveCompositions (param $g i32) (param $k i32) (param $dst i32)
    (call $s_binomial (i32.sub (local.get $g) (i32.const 1))
                      (i32.sub (local.get $k) (i32.const 1)) (local.get $dst)))
"""


def family(g,k,h):
    @lru_cache(None)
    def count(pos,n,hit):
        if not n:
            return int(pos==g and hit)
        return sum(count(j,n-1,hit or j==h) for j in range(pos+1,g-n+2))
    def at(r):
        pos=0
        hit=h<0
        parts=[]
        for n in range(k,0,-1):
            for j in range(pos+1,g-n+2):
                size=count(j,n-1,hit or j==h)
                if r<=size:
                    hit=hit or j==h
                    parts.append(j-pos)
                    pos=j
                    break
                r-=size
        assert r==1 and pos==g and len(parts)==k and hit
        return parts
    total=count(0,k,h<0)
    if g<=9:
        direct=[]
        for cuts in combinations(range(1,g),k-1):
            if h<0 or h in cuts:
                direct.append([b-a for a,b in zip((0,)+cuts,cuts+(g,))])
        assert len(direct)==total and direct==[at(i+1) for i in range(total)]
    return total,at


@lru_cache(None)
def matrix():
    rows=[]
    for g,k in [(g,k) for g in range(6,10) for k in range(6,g+1)]+[(17,6),(17,17),(137,17)]:
        total,direct=family(g,k,-1)
        for h in ([-1]+list(range(1,g)) if g<=9 else [-1,1,g//2,g-1]):
            n,at=family(g,k,h)
            ranks=range(1,n+1) if g<=9 else sorted({1,1+n//2,n})
            rows.append([g,k,h,total,n,[[r,at(r)] for r in ranks]])
    return rows


def summary():
    rows=matrix()
    return dict(familias=len(rows),recuentos_distintos=sum(a!=b for _,_,_,a,b,_ in rows),
                rangos=sum(len(r[-1]) for r in rows),maximo=max(r[3] for r in rows))


def prepare(source,old):
    rows=matrix()
    assert rows==json.loads((q.ROOT/FIX).read_bytes())
    functions=[LEGACY] if old else []
    if not old: assert LEGACY in source
    expected={}
    for i,(g,k,h,total,n,ranks) in enumerate(rows):
        for j in range(0,len(ranks),8):
            name=f"partes_{i:03}_{j:03}"
            body=["(call $s_init_constants)",
                  f"(call $legacyPositiveCompositions (i32.const {g}) (i32.const {k}) (global.get $s_N))"]
            body+=w.read("(global.get $s_N)")
            values=w.words(total)
            body.append(f"(call $s_fi_cutlet_suffix_count (i32.const {g}) (i32.const {k}) (i32.const 0) (i32.const 0) (i32.const {h}) (global.get $s_N))")
            body+=w.read("(global.get $s_N)")
            values+=w.words(n)
            for addr in [46002996,46003000+4*k]:
                body.append(f"(i32.store (i32.const {addr}) (i32.const {addr+10000}))")
            for r,parts in ranks[j:j+8]:
                body+=w.put("(global.get $s_FI_RANK)",r)
                body.append(f"(call $s_build_cutlet_partition (i32.const {g}) (i32.const {k}) (i32.const {h}) (global.get $s_FI_RANK))")
                body.extend(f"(i32.load offset={4*m} (global.get $s_FI_PARTITION))" for m in range(k))
                body.append("(call $s_rank_small (global.get $s_FI_RANK))")
                values+=parts+[1]
            for addr in [46002996,46003000+4*k]:
                body.append(f"(i32.load (i32.const {addr}))")
                values.append(addr+10000)
            expected[name]=values
            functions.append(f'  (func (export "{name}") (result '+" ".join(["i32"]*len(values))+")\n    "+
                             "\n    ".join(body)+")")
    interior(source,functions,expected)
    return q.overlay(source,functions),expected

def interior(source,functions,expected):
    # El índice y el día absoluto pasan por cero en la cuarta puerta interior.
    # El proveedor depende solo del índice. No consulta el día de cálculo.
    saltos=[42,63,84,111,149,251,527,963]
    offsets=[sum(saltos[:j]) for j in range(9)]
    dias=[u-300 for u in offsets]
    assert dias[0]==-300 and dias[4]==0 and dias[8]==1890
    consultas=[t+d for t in dias for d in (-1,0,1)]+[dias[0]-1000,dias[-1]+1000]
    assert len(set(consultas))==29
    exigidas={t:j for j,t in enumerate(dias) if 0<j<8}

    firma="  (func $s_prepare_gate_offsets_and_required\n"
    assert source.count(firma)==1
    original=firma+source.split(firma,1)[1].split("\n\n",1)[0]
    llamada="(call $forward_gap_for_index (local.get $idx))"
    sustituta="(call $qa21_salto (local.get $idx))"
    nombre="  (func $qa21_interior\n"
    assert original.count(llamada)==1 and original.count("(")==original.count(")")
    copia=original.replace(firma,nombre,1).replace(llamada,sustituta,1)
    assert copia.replace(nombre,firma,1).replace(sustituta,llamada,1)==original
    def entero(v):
        return f"(call $w_from_i64 (i64.const {v}))"
    proveedor=["  (func $qa21_salto (param $p i32) (result i32)"]
    for idx,h in enumerate(saltos,-4):
        proveedor.append(f"    (if (i32.eqz (call $w_cmp (local.get $p) {entero(idx)})) (then (return (i32.const {h}))))")
    proveedor.append("    unreachable)")
    functions.extend(["\n".join(proveedor),copia])

    # Reiniciar la zona en cada consulta impide que una omisión de escritura
    # quede encubierta por los datos de la consulta anterior.
    def leer(j):
        return f"(i32.load offset={4*j} (global.get $s_GATE_OFFSETS))"
    prueba=["  (func $qa21_consulta (param $c i32) (param $y i32) (result i32)",
            "    (local $marca i32)","    (local.set $marca (global.get $W_HEAP))"]
    prueba.extend(f"    (i32.store offset={4*j} (global.get $s_GATE_OFFSETS) (i32.const 777777))" for j in range(9))
    prueba.append(f"    (call $qa21_interior (local.get $c) (local.get $y) (i32.const 8) (i32.const {offsets[-1]}))")
    prueba.extend(f"    (if (i32.ne {leer(j)} (i32.const {v})) (then unreachable))" for j,v in enumerate(offsets))
    prueba.append("    (global.set $W_HEAP (local.get $marca)))")
    functions.append("\n".join(prueba))
    campos=[5000,-4,4,dias[0],dias[-1]]
    cuerpo=["(local.set $y (call $year_new "+" ".join(map(entero,campos))+"))"]
    cuerpo.extend(f"(call $qa21_consulta {entero(t)} (local.get $y))" for t in consultas)
    cuerpo.extend(leer(j) for j in range(9))
    valores=[exigidas.get(t,0xffffffff) for t in consultas]+offsets
    assert "interior" not in expected
    expected["interior"]=valores
    functions.append('  (func (export "interior") (result '+" ".join(["i32"]*len(valores))+
                     ") (local $y i32)\n    "+"\n    ".join(cuerpo)+")")
    return expected["interior"]



def exercise(out,source,old,run):
    wat,values=prepare(source,old)
    (out/"sonda.wat").write_text(wat,encoding="utf-8")
    (out/"esperado.json").write_bytes((q.ROOT/FIX).read_bytes())
    wasm=str(out/"sonda.wasm")
    run("compilar-sonda",["wat2wasm",str(out/"sonda.wat"),"-o",wasm])
    run("validar-sonda",["wasm-validate",wasm])
    for name,want in values.items():
        run(name,["wasmkit","run",wasm,name],want)
    return len(values)


def probe(out,raw,old,run):
    (out/"dut.wat").write_bytes(raw)
    run("compilar-dut",["wat2wasm",str(out/"dut.wat"),"-o",str(out/"dut.wasm")])
    run("validar-dut",["wasm-validate",str(out/"dut.wasm")])
    count=exercise(out,raw.decode(),old,run)
    return dict(head=os.environ["GITHUB_SHA"],blob=q.blob(raw),grupos=count,
                fuentes=56,registros=56,aceptacion="PENDIENTE",**summary())

def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    raw=(q.ROOT/q.SRC).read_bytes()

    q.check(q.ROOT,q.SRC,PIN,BASE)
    assert q.git("rev-parse","HEAD:"+FIX)==q.blob((q.ROOT/FIX).read_bytes())
    result=probe(out,raw,True,run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=42,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
