#!/usr/bin/env python3
"""DISCOVERY17. Estabilidad por longitud y orden de apertura entre empates."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage33_patch16 as p
from stage33_patch16 import q

BASE="c025c3ffa11e2b08efd3ac88fc04d8fa50f8e891"
PIN="eb41002b77d0dcccc64a89fcdb46467a192d7547"
PINS={**p.PINS,
      "tests/stage33_patch16.py":"d58832625afd855c07db0ddbe2ba6ba09927f1a8",
      "artifacts/stage33-patch16-acceptance-20261212.md":"8dc27d8b8ffd7a7e4d145043395daf9a692a5b82",
      "tests/stage33_ajuste.py":"b6dac265686ed2d19b02a042ad28e85f95832a9f",
      "artifacts/stage33-ajuste-verificacion-20261212.md":"156f4cbd1ea81bc7c59182af41d374198cec18c0"}
FIX="artifacts/stage34-discovery17-expected-20261212.json"
from itertools import permutations
LEGACY="""  ;; Cada registro guarda longitud, apertura y cierre en 13, 9 y 9 bits.
  (func $yearEntry (param $base i32) (param $i i32) (result i32)
    (i32.add (local.get $base) (i32.shl (local.get $i) (i32.const 2))))

  (func $yearLengthAt (param $base i32) (param $i i32) (result i32)
    (i32.shr_u (i32.load (call $yearEntry (local.get $base) (local.get $i))) (i32.const 18)))

  ;; Mezcla estable por longitud. En caso de empate se conserva la entrada izquierda.
  (func $oldStableLengthSort (param $src i32) (param $dst i32) (param $n i32) (result i32)
    (local $span i32) (local $lo i32) (local $mid i32) (local $hi i32)
    (local $i i32) (local $j i32) (local $k i32) (local $left i32) (local $tmp i32)
    (if (i32.gt_u (local.get $n) (i32.const 51040)) (then unreachable))
    (local.set $span (i32.const 1))
    (block $done (loop $pass
      (br_if $done (i32.ge_u (local.get $span) (local.get $n)))
      (local.set $lo (i32.const 0))
      (block $endPass (loop $pair
        (br_if $endPass (i32.ge_u (local.get $lo) (local.get $n)))
        (local.set $mid (i32.add (local.get $lo) (local.get $span)))
        (if (i32.gt_u (local.get $mid) (local.get $n)) (then (local.set $mid (local.get $n))))
        (local.set $hi (i32.add (local.get $mid) (local.get $span)))
        (if (i32.gt_u (local.get $hi) (local.get $n)) (then (local.set $hi (local.get $n))))
        (local.set $i (local.get $lo)) (local.set $j (local.get $mid)) (local.set $k (local.get $lo))
        (block $merged (loop $merge
          (br_if $merged (i32.ge_u (local.get $k) (local.get $hi)))
          (local.set $left (i32.ge_u (local.get $j) (local.get $hi)))
          (if (i32.and (i32.lt_u (local.get $i) (local.get $mid)) (i32.lt_u (local.get $j) (local.get $hi)))
            (then (local.set $left (i32.le_u (call $yearLengthAt (local.get $src) (local.get $i))
                                            (call $yearLengthAt (local.get $src) (local.get $j))))))
          (if (local.get $left)
            (then (local.set $tmp (local.get $i)) (local.set $i (i32.add (local.get $i) (i32.const 1))))
            (else (local.set $tmp (local.get $j)) (local.set $j (i32.add (local.get $j) (i32.const 1)))))
          (i32.store (call $yearEntry (local.get $dst) (local.get $k))
                     (i32.load (call $yearEntry (local.get $src) (local.get $tmp))))
          (local.set $k (i32.add (local.get $k) (i32.const 1))) (br $merge)))
        (local.set $lo (local.get $hi)) (br $pair)))
      (local.set $tmp (local.get $src)) (local.set $src (local.get $dst)) (local.set $dst (local.get $tmp))
      (local.set $span (i32.shl (local.get $span) (i32.const 1))) (br $pass)))
    (local.get $src))
"""


def matrix():
    # Puertas cada 42 días, paso 6..8, tres grupos de tamaño 3, 2 y 1.
    cases=[(k*42,i,i+k) for k in range(6,9) for i in range(9-k)]
    pack=lambda a:[(v<<18)+(i<<9)+j for v,i,j in a]
    expected=pack(cases)
    return [[pack(order),pack(sorted(order,key=lambda t:t[0])),expected] for order in permutations(cases)]


def summary():
    rows=matrix()
    return dict(permutaciones=len(rows),ordenes_distintos=sum(a!=b for _,a,b in rows),
                rangos_distintos=sum(x!=y for _,a,b in rows for x,y in zip(a,b)))


def prepare(source,old):
    rows=matrix()
    assert rows==json.loads((q.ROOT/FIX).read_bytes())
    functions=[LEGACY] if old else []
    if not old: assert LEGACY in source
    expected={}
    for i in range(0,len(rows),8):
        name=f"empate_{i:03}"
        guards=[60000-4,60024,60100-4,60124]
        body=[f"(i32.store (i32.const {a}) (i32.const {a+700000}))" for a in guards]
        values=[]
        for entries,stable,fixed in rows[i:i+8]:
            body.extend(f"(i32.store (i32.const {60000+4*j}) (i32.const {x}))" for j,x in enumerate(entries))
            body.append("(local.set $list (call $oldStableLengthSort (i32.const 60000) (i32.const 60100) (i32.const 6)))")
            def observe(answers):
                body.extend(f"(i32.load offset={j*4} (local.get $list))" for j in range(6))
                values.extend(answers)
            observe(stable)
            if not old:
                body.append("(call $patchOpeningRuns (local.get $list) (i32.const 6))")
                observe(fixed)
        body.extend(f"(i32.load (i32.const {a}))" for a in guards)
        values.extend(a+700000 for a in guards)
        expected[name]=values
        functions.append(f'  (func (export "{name}") (result '+" ".join(["i32"]*len(values))+") (local $list i32)\n    "+
                         "\n    ".join(body)+")")
    for n in [3,4,5]:
        order=[(336,311),(336,310),(252,309),(294,308),(336,307)][:n]
        pack=lambda a:[(v<<18)+(i<<9)+i+v//42 for v,i in a]
        body=[f"(i32.store (i32.const {60000+j*4}) (i32.const {x}))" for j,x in enumerate(pack(order))]
        body.append(f"(local.set $list (call $oldStableLengthSort (i32.const 60000) (i32.const 60100) (i32.const {n})))")
        name=f"alto_{n}"
        body.append("(local.get $list)")
        want=[60000 if n<5 else 60100]
        for phase in range(1 if old else 2):
            if phase:body.append(f"(call $patchOpeningRuns (local.get $list) (i32.const {n}))")
            body.extend(f"(i32.load offset={j*4} (local.get $list))" for j in range(n))
            want.extend(pack(sorted(order) if phase else sorted(order,key=lambda a:a[0])))
        expected[name]=want
        functions.append(f'  (func (export "{name}") (result '+" ".join(["i32"]*len(want))+") (local $list i32)\n    "+
                         "\n    ".join(body)+")")
    integrar(source,functions,expected)
    return q.overlay(source,functions),expected

def integrar(source,functions,expected):
    # El día consultado coincide con la puerta central. Los extremos de la
    # ventana están a nueve saltos de 642 días, exactamente 5778 por lado.
    dias=[4222+642*i for i in range(19)]
    candidatos=sorted((b-a,a,b,100+i,100+j)
                      for i,a in enumerate(dias) for j,b in enumerate(dias)
                      if a<10000<=b and j-i>=6 and 252<=b-a<=5778)
    assert len(candidatos)==30
    assert [sum(c[0]==k*642 for c in candidatos) for k in (6,7,8,9)]==[6,7,8,9]

    inicio="  (func $year5000_wide "
    assert source.count(inicio)==1
    copia=inicio+source.split(inicio,1)[1].split("\n  (func ",1)[0].rstrip()
    ventana="(call $fill_gate_table_window (local.get $low) (local.get $high) (local.get $table))"
    eleccion="""    (call $sauce_wide (local.get $cDay) (local.get $cDay))
    (local.set $dir (call $ask (i32.const 1) (i32.const 10) (global.get $TMP4)))
    (local.set $rank (call $choose_small_n (global.get $TMP4) (local.get $dir) (local.get $total)))"""
    # Se impone el rango únicamente después de comprobar el total obtenido.
    for anterior,nuevo in [(inicio,"  (func $qa17_anio "),
                           (ventana,ventana.replace("$fill_gate_table_window","$qa17_ventana")),
                           (eleccion,"""    (if (i32.ne (local.get $total) (i32.const 30)) (then unreachable))
    (local.set $rank (global.get $qa17_rango))""")]:
        assert copia.count(anterior)==1
        copia=copia.replace(anterior,nuevo,1)
    assert "(call $year_new" in copia and "(local.get $chosenI)" in copia and "(local.get $chosenJ)" in copia
    functions.append("""  (global $qa17_rango (mut i32) (i32.const 0))
  (func $qa17_positivo (param $p i32) (result i32)
    (if (i32.ne (call $w_sign (local.get $p)) (i32.const 1)) (then unreachable))
    (if (i32.ne (call $w_len (local.get $p)) (i32.const 1)) (then unreachable))
    (call $w_limb (local.get $p) (i32.const 0)))
  (func $qa17_ventana (param $bajo i32) (param $alto i32) (param $tabla i32) (result i32)
    (local $i i32) (local $distancia i32)
    (if (i32.ne (call $qa17_positivo (local.get $bajo)) (i32.const 4222)) (then unreachable))
    (if (i32.ne (call $qa17_positivo (local.get $alto)) (i32.const 15778)) (then unreachable))
    (loop $otra
      (local.set $distancia (i32.mul (local.get $i) (i32.const 642)))
      (call $gate_table_store (local.get $tabla) (local.get $i)
        (call $w_from_i64 (i64.extend_i32_u (i32.add (i32.const 100) (local.get $i))))
        (call $w_from_i64 (i64.extend_i32_u (i32.add (i32.const 4222) (local.get $distancia))))
        (local.get $distancia))
      (local.set $i (i32.add (local.get $i) (i32.const 1)))
      (br_if $otra (i32.lt_u (local.get $i) (i32.const 19))))
    (local.get $i))""")
    functions.append(copia)
    functions.append("""  (func $qa17_par (param $r i32) (result i32 i32 i32 i32 i32)
    (local $marca i32) (local $c i32) (local $y i32) (local $a i32) (local $b i32)
    (local.set $marca (global.get $W_HEAP))
    (local.set $c (call $w_from_i64 (i64.const 10000)))
    (global.set $qa17_rango (local.get $r))
    (local.set $y (call $qa17_anio (local.get $c)))
    (if (i32.ne (call $qa17_positivo (call $year_number (local.get $y))) (i32.const 5000)) (then unreachable))
    (if (i32.eqz (call $year_interval_contains (local.get $y) (local.get $c))) (then unreachable))
    (local.set $a (call $qa17_positivo (call $year_open_day (local.get $y))))
    (local.set $b (call $qa17_positivo (call $year_close_day (local.get $y))))
    (call $qa17_positivo (call $year_open_idx (local.get $y)))
    (call $qa17_positivo (call $year_close_idx (local.get $y)))
    (local.get $a) (local.get $b) (i32.sub (local.get $b) (local.get $a))
    (global.set $W_HEAP (local.get $marca)))""")
    for i in range(0,len(candidatos),6):
        nombre=f"pares17_{i+1:02}"
        assert nombre not in expected
        bloque=candidatos[i:i+6]
        expected[nombre]=[v for largo,a,b,u,w in bloque for v in (u,w,a,b,largo)]
        tipos=" ".join(["i32"]*len(expected[nombre]))
        cuerpo="\n    ".join(f"(call $qa17_par (i32.const {r}))" for r in range(i+1,i+1+len(bloque)))
        functions.append(f'  (func (export "{nombre}") (result {tipos})\n    {cuerpo})')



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
    result.update(etapa=34,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
