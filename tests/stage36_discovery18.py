#!/usr/bin/env python3
"""DISCOVERY18. Medir el salto de 365 días frente a la caminata real por registros."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage35_patch17 as p
from stage35_patch17 import q

BASE="18bc5de880f832f1c8f871758381e578b6eaf3af"
PIN="2314eb776dcaeecfee063b91793e96489c623891"
PINS={**p.PINS,
      "tests/stage35_patch17.py":"bb9d688e2004affdfe7f4949ced629cc34527fee",
      "artifacts/stage35-patch17-acceptance-20261212.md":"9befbccb89b67a31a4da823bfb6b9cb07fd1114e"}
FIX="artifacts/stage36-discovery18-expected-20261212.json"
import stage02_b03_signed_year_oracle as ref
LEGACY="""  ;; Estimación histórica desde el primer día del año. La división redondea hacia abajo.
  (func $oldJumpGuess (param $anchor i32) (param $target i32) (result i32)
    (local $first i32) (local $d i32) (local $neg i32) (local $i i32) (local $v i64) (local $r i64)
    (local.set $first (call $w_copy (call $year_open_day (local.get $anchor))))
    (call $w_add_small_signed_inplace (local.get $first) (i32.const 1))
    (local.set $neg (i32.lt_s (call $w_cmp (local.get $target) (local.get $first)) (i32.const 0)))
    (local.set $d (call $w_abs_diff (local.get $target) (local.get $first)))
    (local.set $i (call $w_len (local.get $d)))
    (block $done (loop $divide
      (br_if $done (i32.eqz (local.get $i)))
      (local.set $i (i32.sub (local.get $i) (i32.const 1)))
      (local.set $v (i64.add (i64.shl (local.get $r) (i64.const 30))
                             (i64.extend_i32_u (call $w_limb (local.get $d) (local.get $i)))))
      (call $w_set_limb_internal (local.get $d) (local.get $i)
        (i32.wrap_i64 (i64.div_u (local.get $v) (i64.const 365))))
      (local.set $r (i64.rem_u (local.get $v) (i64.const 365)))
      (br $divide)))
    (call $w_set_sign (local.get $d) (if (result i32) (local.get $neg) (then (i32.const -1)) (else (i32.const 1))))
    (call $w_normalize (local.get $d))
    (if (i32.and (local.get $neg) (i64.ne (local.get $r) (i64.const 0)))
      (then (call $w_add_small_signed_inplace (local.get $d) (i32.const -1))))
    (call $w_add_signed (call $year_number (local.get $anchor)) (local.get $d)))
"""


def matrix():
    years=registros()
    first=years[4][3]+1
    targets={first+k for k in [-731,-730,-729,-366,-365,-364,-1,0,1,364,365,366,729,730,731]}
    for y,i,j,a,b in years:
        targets.update([a,a+1,a+2,(a+b)//2,b-1,b,b+1])
    rows=[]
    for t in sorted(targets):
        hit=[r for r in years if r[3]<t<=r[4]]
        if not hit:continue
        assert len(hit)==1
        y,i,j,a,b=hit[0]
        rows.append([t,5000+(t-first)//365,y,i,j,a,b,max(y-5000,0),max(5000-y,0)])
    limits=[-(2**63),2**63-1,first-5000*365,first-5000*365-1,first-5000*365+1]
    return dict(anios=years,recorridos=rows,estimaciones=[[t,5000+(t-first)//365] for t in limits])


def summary():
    rows=matrix()["recorridos"]
    return dict(recorridos=len(rows),diferencias=sum(r[1]!=r[2] for r in rows),
                avances=sum(r[-2] for r in rows),retrocesos=sum(r[-1] for r in rows),extremos=5)


def prepare(source,old):
    data=matrix()
    assert data==json.loads((q.ROOT/FIX).read_bytes())
    functions=[LEGACY] if old else []
    if not old:assert LEGACY in source
    caminos(source,functions)
    expected={}
    tests=data["recorridos"]+data["estimaciones"]
    for i,row in enumerate(tests):
        t,guess=row[:2]
        label=f"salto_{i:02}"
        body=["(local.set $c (call $w_from_i64 (i64.const -15055671)))",
              f"(local.set $t (call $w_from_i64 (i64.const {t})))",
              "(local.set $y (call $qa18_inicio (local.get $c)))"]
        values=[]
        def read(expr,x):
            k=(abs(x).bit_length()+29)//30
            body.extend([f"(local.set $p {expr})","(call $w_sign (local.get $p))","(call $w_len (local.get $p))"])
            body.extend(f"(call $w_limb (local.get $p) (i32.const {j}))" for j in range(k))
            values.extend([0xffffffff if x<0 else int(x>0),k]+[(abs(x)>>(30*j))%(2**30) for j in range(k)])
        read("(call $oldJumpGuess (local.get $y) (local.get $t))",guess)
        read("(call $year_open_day (local.get $y))",data["anios"][4][3])
        if len(row)>2:
            body.append("(local.set $y (call $qa18_camino (local.get $c) (local.get $t)))")
            for field,x in zip(["number","open_idx","close_idx","open_day","close_day"],row[2:7]):
                read(f"(call $year_{field} (local.get $y))",x)
            body+=["(global.get $qa18_avance)","(global.get $qa18_retroceso)",
                   "(call $year_interval_contains (local.get $y) (local.get $t))"]
            values+=row[-2:]+[1]
        read("(local.get $t)",t)
        expected[label]=values
        functions.append(f'  (func (export "{label}") (result '+" ".join(["i32"]*len(values))+
                         ") (local $c i32) (local $t i32) (local $y i32) (local $p i32)\n    "+
                         "\n    ".join(body)+")")
    return q.overlay(source,functions),expected

import stage02_b03_signed_year_oracle as ref


def registros():
    # Cada sello parte de su extremo conocido. Los recorridos son independientes.
    tabla=ref.Gates()
    i,j=ref.foundation(tabla)
    f=ref.ANCHOR
    assert f==-15055671
    centro=[5000,i,j,f+tabla.get(i),f+tabla.get(j)]
    assert centro[3]<f<=centro[4]
    filas=[centro]
    for sentido,consulta,extremo,sello in [(1,ref.forward_probe,2,11),(-1,ref.backward_probe,1,12)]:
        previo=centro
        for _ in range(4):
            prueba=consulta(tabla,previo[0],previo[extremo])
            assert prueba["seal"]==sello and int(prueba["source_year"])==previo[0]
            dato=prueba["record"]
            actual=[dato[k] for k in ("year","open_index","close_index","open_day","close_day")]
            assert actual[0]==previo[0]+sentido and dato["length"]==actual[4]-actual[3]
            filas.append(actual)
            previo=actual
    filas.sort()
    assert [r[0] for r in filas]==list(range(4996,5005))
    for anio,a,b,inicio,fin in filas:
        assert b-a>=6 and 252<=fin-inicio<=5778
        assert (inicio,fin)==(f+tabla.get(a),f+tabla.get(b))
    assert all((u[2],u[4])==(v[1],v[3]) for u,v in zip(filas,filas[1:]))
    return filas


def caminos(source,functions):
    # La copia conserva las comparaciones y cualquier diagnóstico del motor.
    firma="  (func $find_target_year_wide "
    assert source.count(firma)==1
    inicio=source.index(firma)
    fin=source.index("\n\n",inicio)
    while True:
        lineas=[x.split(";;",1)[0] for x in source[inicio:fin].splitlines()]
        if sum(x.count("(")-x.count(")") for x in lineas)==0:
            break
        fin=source.index("\n\n",fin+2)
    original=source[inicio:fin]
    cambios=[(firma,"  (func $qa18_camino "),
             ("(call $year5000_wide ","(call $qa18_inicio "),
             ("(call $next_year_wide ","(call $qa18_mas "),
             ("(call $previous_year_wide ","(call $qa18_menos ")]
    copia=original
    for antes,despues in cambios:
        assert copia.count(antes)==1 and despues not in copia
        copia=copia.replace(antes,despues,1)
    inversa=copia
    for antes,despues in cambios:
        inversa=inversa.replace(despues,antes,1)
    assert inversa==original

    # Únicamente se suministran registros por número de año vecino. El día
    # objetivo queda exclusivamente en el bucle de búsqueda copiado.
    filas=registros()
    casos=[]
    for fila in filas:
        campos=" ".join(f"(call $w_from_i64 (i64.const {v}))" for v in fila)
        casos.append(f"""    (if (i32.eq (local.get $numero) (i32.const {fila[0]}))
      (then (return (call $year_new {campos}))))""")
    soporte="""  (global $qa18_avance (mut i32) (i32.const 0))
  (global $qa18_retroceso (mut i32) (i32.const 0))
  (func $qa18_registro (param $numero i32) (result i32)
"""+ "\n".join(casos)+"""
    unreachable)
  (func $qa18_inicio (param $c i32) (result i32)
    (if (call $w_cmp (local.get $c) (call $w_from_i64 (i64.const -15055671))) (then unreachable))
    (global.set $qa18_avance (i32.const 0))
    (global.set $qa18_retroceso (i32.const 0))
    (call $qa18_registro (i32.const 5000)))
  (func $qa18_numero (param $y i32) (result i32)
    (local $p i32)
    (local.set $p (call $year_number (local.get $y)))
    (if (i32.ne (call $w_sign (local.get $p)) (i32.const 1)) (then unreachable))
    (if (i32.ne (call $w_len (local.get $p)) (i32.const 1)) (then unreachable))
    (call $w_limb (local.get $p) (i32.const 0)))
  (func $qa18_mas (param $c i32) (param $y i32) (result i32)
    (local $n i32)
    (local.set $n (call $qa18_numero (local.get $y)))
    (if (i32.lt_u (local.get $n) (i32.const 5000)) (then unreachable))
    (global.set $qa18_avance (i32.add (global.get $qa18_avance) (i32.const 1)))
    (call $qa18_registro (i32.add (local.get $n) (i32.const 1))))
  (func $qa18_menos (param $c i32) (param $y i32) (result i32)
    (local $n i32)
    (local.set $n (call $qa18_numero (local.get $y)))
    (if (i32.gt_u (local.get $n) (i32.const 5000)) (then unreachable))
    (global.set $qa18_retroceso (i32.add (global.get $qa18_retroceso) (i32.const 1)))
    (call $qa18_registro (i32.sub (local.get $n) (i32.const 1))))"""
    assert "$tDay" not in soporte
    functions.extend([soporte,copia])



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
    result.update(etapa=36,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
