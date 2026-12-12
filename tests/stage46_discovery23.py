#!/usr/bin/env python3
"""DISCOVERY23. Medir el coste de todas las filas sin materializar la lista."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage45_patch22 as p
from stage45_patch22 import q

BASE="a1d28ef201d9ecfd121dfa136608f413680c049c"
PIN="9c87847e3286254ec0fcfba1482f5f69d0dcb573"
PINS={**p.PINS,
      "tests/stage45_patch22.py":"d4a9232cf4e2f8b05aed6dfe9e5621c1b960ca72",
      "artifacts/stage45-patch22-acceptance-20261212.md":"7f170f9de48540f45173c3594795f1a7b0852307"}
FIX="artifacts/stage46-discovery23-expected-20261212.json"
LEGACY="""  ;; La interfaz antigua pide todas las filas. Medir la carga sin reservarlas.
  (func $legacyAllRowsBytes (param $count i32) (param $k i32) (param $bytes i32)
    (call $s_mul_small (local.get $bytes) (local.get $count) (i32.shl (local.get $k) (i32.const 2))))
"""
CAP=768*1024**2


def words(x):
    n=(x.bit_length()+29)//30
    return [n]+[x//2**(30*j)%2**30 for j in range(n)]


def summary():
    rows=matrix()
    return dict(familias=len(rows),rangos_previstos=sum(len(r[3]) for r in rows),
                excesos=sum(4*k*n>CAP for l,k,n,v in rows),bytes_maximos=max(4*k*n for l,k,n,v in rows))


def prepare(source,old):
    rows=matrix()
    assert rows==json.loads((q.ROOT/FIX).read_bytes())
    functions=[LEGACY] if old else []
    expected={}
    if not old:assert LEGACY in source
    assert "(memory (export \"memory\") 1024 12288)" in source
    for i,(l,k,n,items) in enumerate(rows):
        name=f"lista_{i:02}"
        body=["(local.set $pages (memory.size))","(local.set $mark (global.get $W_HEAP))",
              "(call $s_init_constants)","(call $s_from_u64 (global.get $s_FIRST) (i64.const 805306368))"]
        args=f"(i32.const {l}) (i32.const {k})"
        if old:
            body.append(f"(call $s_count_bounded {args} (i32.const 4) (i32.const 123) (global.get $s_N))")
        else:
            body.append(f"(call $VirtualLegacyListCount {args} (global.get $s_N))")
        body.append(f"(call $legacyAllRowsBytes (global.get $s_N) (i32.const {k}) (global.get $s_RESULT))")
        values=[]
        for cell,x in [("N",n),("RESULT",4*k*n)]:
            body.extend(f"(i32.load offset={4*j} (global.get $s_{cell}))" for j in range(len(words(x))))
            values+=words(x)
        body.append("(i32.gt_s (call $s_cmp (global.get $s_RESULT) (global.get $s_FIRST)) (i32.const 0))")
        values.append(int(4*k*n>CAP))
        if not old:
            guards=[180348,180352+4*k]
            for a in guards:body.append(f"(i32.store (i32.const {a}) (i32.const {a+300000}))")
            for rank,parts in items:
                body.extend(f"(i32.store offset={4*j} (global.get $s_BC_RANK) (i32.const {v}))" for j,v in enumerate(words(rank)))
                body.append(f"(call $VirtualLegacyListItemAt1 {args} (global.get $s_BC_RANK))")
                body.extend(f"(i32.load offset={4*j} (global.get $s_LENGTHS))" for j in range(k))
                body.append("(call $s_rank_small (global.get $s_BC_RANK))")
                values+=parts+[1]
            body.extend(f"(i32.load (i32.const {a}))" for a in guards)
            values.extend(a+300000 for a in guards)
        body+=["(i32.eq (memory.size) (local.get $pages))","(i32.eq (global.get $W_HEAP) (local.get $mark))"]
        values+=[1,1]
        expected[name]=values
        functions.append(f'  (func (export "{name}") (result '+" ".join(["i32"]*len(values))+
                         ") (local $pages i32) (local $mark i32)\n    "+"\n    ".join(body)+")")
    return q.overlay(source,functions),expected

def matrix():
    from functools import lru_cache
    from math import comb

    # Restar cuatro días por mes transforma cada longitud en un entero 0..119.
    # El coeficiente de x^s en (1-x^120)^k / (1-x)^k da el tamaño del bloque.
    @lru_cache(maxsize=32768)
    def contar(total,k):
        if k==0:
            return int(total==0)
        s=total-4*k
        if not 0<=s<=119*k:
            return 0
        return sum((-1)**j*comb(k,j)*comb(s-120*j+k-1,k-1)
                   for j in range(s//120+1))

    # Verificación independiente por convolución de ventanas de 120 términos.
    # Se guardan únicamente recuentos de sufijos, nunca la familia de listas.
    dp=[[1]]
    for k in range(1,48):
        previa=dp[-1]
        fila=[]
        ventana=0
        for s in range(119*k+1):
            if s<len(previa):
                ventana+=previa[s]
            if s>=120:
                ventana-=previa[s-120]
            fila.append(ventana)
        assert fila==fila[::-1] and sum(fila)==120**k
        dp.append(fila)

    def elemento(total,k,rango):
        assert 1<=rango<=contar(total,k)
        posicion=rango
        resto=total
        lista=[]
        for cola in range(k-1,-1,-1):
            menor=max(4,resto-123*cola)
            mayor=min(123,resto-4*cola)
            for largo in range(menor,mayor+1):
                bloque=contar(resto-largo,cola)
                assert bloque==dp[cola][resto-largo-4*cola]>0
                if posicion<=bloque:
                    lista.append(largo)
                    resto-=largo
                    break
                posicion-=bloque
            else:
                raise AssertionError("Rango sin bloque admisible")
        assert posicion==1 and resto==0 and sum(lista)==total and len(lista)==k
        # Reconstruir el rango sumando todos los sufijos de prefijos menores.
        inverso=1
        s=total-4*k
        for j,largo in enumerate(lista):
            assert 4<=largo<=123
            sufijos=dp[k-j-1]
            inverso+=sum(sufijos[s-largo+5:s+1])
            s-=largo-4
        assert s==0 and inverso==rango
        return lista

    casos=[(252,k) for k in range(3,48)]
    casos.extend([(369,3),(1270,20),(1587,25),(2032,32),(2540,40),
                  (2984,47),(2985,47),(4224,47),(5658,46),(5777,47),(5778,47)])
    m=(1<<127)-1
    filas=[]
    for total,k in casos:
        assert 252<=total<=5778 and max(3,(total+122)//123)<=k<=min(47,total//4)
        cantidad=contar(total,k)
        assert cantidad==dp[k][total-4*k]>0
        rangos={1,(cantidad+1)//2,cantidad}
        if (total,k)==(2984,47):
            for corte in (m,m*m):
                rangos.update((corte-1,corte,corte+1))
        if (total,k)==(5778,47):
            rangos.update((2,cantidad-1))
        muestras=[[r,elemento(total,k,r)] for r in sorted(rangos)]
        assert all(u[1]<v[1] for u,v in zip(muestras,muestras[1:]))
        filas.append([total,k,cantidad,muestras])
    assert len(filas)==len(set(casos))==56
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
    result.update(etapa=46,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
