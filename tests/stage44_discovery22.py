#!/usr/bin/env python3
"""DISCOVERY22. Comparar los dígitos del generador de nombres con permutaciones parciales."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage43_patch21 as p
from stage43_patch21 import q

BASE="76bcf96c376b7201984364b40182fc958e40b623"
PIN="bca5f60eb5bfdfada9f7d1f3584b13c89ed42051"
PINS={**p.PINS,
      "tests/stage43_patch21.py":"be2b3b6d22f1f822533171317154f9de764ed9d0",
      "artifacts/stage43-patch21-acceptance-20261212.md":"6ea2d59bbc496461ed9119b04bf0f03a4dee0678"}
FIX="artifacts/stage44-discovery22-expected-20261212.json"
LEGACY="""  ;; El generador antiguo consume primero el dígito menos significativo.
  ;; Permite repeticiones y no elimina los nombres que ya han aparecido.
  (func $legacyNameRowWithRepeats (param $n i32) (param $k i32) (param $rank i32) (param $out i32)
    (local $i i32) (local $j i32) (local $r i64) (local $v i64)
    (if (i32.or (i32.eqz (local.get $n)) (i32.gt_u (local.get $k) (local.get $n))) (then unreachable))
    (call $s_sub_small (global.get $s_Q) (local.get $rank) (i32.const 1))
    (block $done (loop $digits
      (br_if $done (i32.ge_u (local.get $i) (local.get $k)))
      (local.set $r (i64.const 0))
      (local.set $j (call $s_len (global.get $s_Q)))
      (block $next (loop $divide
        (br_if $next (i32.eqz (local.get $j)))
        (local.set $j (i32.sub (local.get $j) (i32.const 1)))
        (local.set $v (i64.add (i64.shl (local.get $r) (i64.const 30))
          (i64.extend_i32_u (call $s_limb (global.get $s_Q) (local.get $j)))))
        (local.set $r (i64.rem_u (local.get $v) (i64.extend_i32_u (local.get $n))))
        (call $s_set_limb (global.get $s_Q) (local.get $j)
          (i32.wrap_i64 (i64.div_u (local.get $v) (i64.extend_i32_u (local.get $n)))))
        (br $divide)))
      (call $s_normalize (global.get $s_Q))
      (i32.store (i32.add (local.get $out) (i32.shl (local.get $i) (i32.const 2)))
                 (i32.add (i32.wrap_i64 (local.get $r)) (i32.const 1)))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $digits))))
"""


def summary():
    rows=matrix()
    return dict(filas=len(rows),repetidas=sum(len(set(a))<k for n,k,r,t,a,b in rows),
                diferencias=sum(a!=b for n,k,r,t,a,b in rows),coincidencias=sum(a==b for n,k,r,t,a,b in rows))


def prepare(source,old):
    rows=matrix()
    assert rows==json.loads((q.ROOT/FIX).read_bytes())
    functions=[LEGACY] if old else []
    expected={}
    if not old:assert LEGACY in source
    for i,(n,k,rank,size,bad,good) in enumerate(rows):
        name=f"nombres_{i:03}"
        out=46001000 if n<=17 else 46002000
        temp=46110000
        guards=[temp-4,temp+4*k,out-4,out+4*k]
        body=["(call $s_init_constants)"]
        body.extend(f"(i32.store (i32.const {a}) (i32.const {a+100000}))" for a in guards)
        def words(v):
            count=(v.bit_length()+29)//30
            return [count]+[(v>>(30*j))%2**30 for j in range(count)]
        body.extend(f"(i32.store offset={4*j} (global.get $s_FI_RANK) (i32.const {v}))" for j,v in enumerate(words(rank)))
        args=f"(i32.const {n}) (i32.const {k})"
        body.append(f"(call $s_fi_falling_factorial {args} (global.get $s_N))")
        values=words(size)
        body.extend(f"(i32.load offset={4*j} (global.get $s_N))" for j in range(len(values)))
        args+=" (global.get $s_FI_RANK)"
        if old:
            body.extend([f"(call $legacyNameRowWithRepeats {args} (i32.const {temp}))",
                         f"(call $s_fi_unrank_names {args} (i32.const {out}))"])
        else:
            body.append(f"(call $namesAfterComparison {args} (i32.const {out}))")
            values.append(int(bad==good))
        for a,v in [(temp,bad),(out,good)]:
            body.extend(f"(i32.load (i32.const {a+4*j}))" for j in range(k))
            values.extend(v)
        body.append("(call $s_rank_small (global.get $s_FI_RANK))")
        values.append(1)
        body.extend(f"(i32.load (i32.const {a}))" for a in guards)
        values.extend(a+100000 for a in guards)
        expected[name]=values
        functions.append(f'  (func (export "{name}") (result '+" ".join(["i32"]*len(values))+")\n    "+
                         "\n    ".join(body)+")")
    return q.overlay(source,functions),expected

def matrix():
    from itertools import permutations
    from math import factorial,prod

    # Solo se materializa el espacio completo para los dos modelos pequeños.
    filas=[]
    m=(1<<127)-1
    especiales={25:(m-1,m),26:(m,m+1),47:(m-1,m+1)}
    for n,tamanos in ((17,range(6,18)),(47,range(3,48)),(3,range(1,4)),(4,range(1,4))):
        for k in tamanos:
            total=prod(range(n-k+1,n+1))
            assert total==factorial(n)//factorial(n-k)
            interiores=especiales[k] if n==47 and k in especiales else (1+total//2,)
            rangos=(1,*interiores,total)
            assert list(rangos)==sorted(set(rangos))
            for rango in rangos:
                assert 1<=rango<=total
                # La lectura antigua ignora los nombres ya consumidos.
                antiguo=[1+((rango-1)//n**j)%n for j in range(k)]
                assert 1+sum((v-1)*n**j for j,v in enumerate(antiguo))==rango

                # Cada posible prefijo separa bloques lexicográficos de igual tamaño.
                libres=list(range(1,n+1))
                correcto=[]
                resto=rango-1
                bloque=total
                for _ in range(k):
                    bloque,residuo=divmod(bloque,len(libres))
                    assert residuo==0
                    posicion,resto=divmod(resto,bloque)
                    correcto.append(libres.pop(posicion))
                assert resto==0 and bloque==1 and len(set(correcto))==k

                # Inversión por conteo de nombres menores y bases decrecientes.
                acumulado=0
                for j,v in enumerate(correcto):
                    menores=v-1-sum(x<v for x in correcto[:j])
                    assert 0<=menores<n-j
                    acumulado=acumulado*(n-j)+menores
                assert acumulado+1==rango
                if n<=4:
                    assert tuple(correcto)==list(permutations(range(1,n+1),k))[rango-1]
                filas.append([n,k,rango,total,antiguo,correcto])
    assert len(filas)==192
    return filas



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
    result.update(etapa=44,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
