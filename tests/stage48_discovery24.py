#!/usr/bin/env python3
"""DISCOVERY24. Contrastar elección diaria, cierre por subconjuntos y orden lexicográfico cronológico."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage47_patch23 as p
from stage47_patch23 import q

BASE="2da5db537aa3b272fc8f6c30b926d21dabe4a385"
PIN="83bbf2d431b9b5a915ac2570a0862a114741e167"
PINS={**p.PINS,
      "tests/stage47_patch23.py":"df21600ac9520caf7dc2ccdf3e61fb7d10d17dce",
      "artifacts/stage47-patch23-acceptance-20261212.md":"20774ce4ed151bedab7d9dcfabc3448cfb832032"}
FIX="artifacts/stage48-discovery24-expected-20261212.json"
LEGACY="""  ;; Anexo B, §16. La rotación al agotar un mes siempre avanza.
  (global $ghostWeave i32 (i32.const 49300000))
  (global $ghostQuota i32 (i32.const 49330000))
  (func $legacyChooseEachDaySeparately (param $direction i32)
    (local $m i32) (local $t i32) (local $index i32) (local $tried i32)
    (local $addr i32) (local $capacity i32) (local $total i32)
    (local.set $m (global.get $s_MONTH_COUNT))
    (if (i32.gt_u (i32.sub (local.get $m) (i32.const 1)) (i32.const 46)) (then unreachable))
    (if (i32.gt_u (global.get $s_YEAR_LENGTH) (i32.const 5778)) (then unreachable))
    (if (i32.and (i32.ne (local.get $direction) (i32.const 1))
                 (i32.ne (local.get $direction) (i32.const -1))) (then unreachable))
    (loop $init
      (local.set $capacity (call $s_ws_len (local.get $index)))
      (if (i32.gt_u (i32.sub (local.get $capacity) (i32.const 1)) (i32.const 122)) (then unreachable))
      (local.set $total (i32.add (local.get $total) (local.get $capacity)))
      (i32.store (i32.add (global.get $ghostQuota) (i32.shl (local.get $index) (i32.const 2))) (local.get $capacity))
      (local.set $index (i32.add (local.get $index) (i32.const 1)))
      (br_if $init (i32.lt_u (local.get $index) (local.get $m))))
    (if (i32.ne (local.get $total) (global.get $s_YEAR_LENGTH)) (then unreachable))
    (call $s_copy (global.get $s_CUR) (global.get $s_FIRST))
    (loop $days
      (local.set $index (call $r_mod_small (global.get $s_CUR) (local.get $m)))
      (if (i32.eqz (local.get $index)) (then (local.set $index (local.get $m))))
      (local.set $index (i32.sub (local.get $index) (i32.const 1)))
      (local.set $tried (i32.const 0))
      (block $found (loop $rotate
        (local.set $addr (i32.add (global.get $ghostQuota) (i32.shl (local.get $index) (i32.const 2))))
        (br_if $found (i32.load (local.get $addr)))
        (local.set $tried (i32.add (local.get $tried) (i32.const 1)))
        (if (i32.ge_u (local.get $tried) (local.get $m)) (then unreachable))
        (local.set $index (i32.rem_u (i32.add (local.get $index) (i32.const 1)) (local.get $m)))
        (br $rotate)))
      (i32.store (i32.add (global.get $ghostWeave) (i32.shl (local.get $t) (i32.const 2)))
                 (i32.add (local.get $index) (i32.const 1)))
      (i32.store (local.get $addr) (i32.sub (i32.load (local.get $addr)) (i32.const 1)))
      (call $s_ring_step (global.get $s_CUR) (local.get $direction))
      (local.set $t (i32.add (local.get $t) (i32.const 1)))
      (br_if $days (i32.lt_u (local.get $t) (local.get $total)))))
"""


def cases():
    rows=matrix()
    return [r+[c[1]] for r,c in zip(rows,matrix.cierres,strict=True)]


def summary():
    rows=cases()
    return dict(tejidos=len(rows),dias=sum(len(r[5]) for r in rows),
                legado_distinto=sum(r[5]!=r[6] for r in rows),
                cierre_distinto=sum(r[7]!=r[6] for r in rows))


def prepare(source,old):
    rows=cases()
    assert rows==json.loads((q.ROOT/FIX).read_bytes())
    assert any(r[7]!=r[6] for r in rows) and any(r[5]==r[6] for r in rows)
    functions=[LEGACY] if old else []
    if not old:assert LEGACY in source
    expected={}
    for i,(lengths,first,step,count,rank,ghost,correct,closure) in enumerate(rows):
        name=f"tejido_{i:02}"
        l=sum(lengths)
        k=len(lengths)
        guards=[49299996,49300000+4*l,49329996,49330000+4*k,48999996,49000000+4*l]
        body=["(call $s_init_constants)",f"(global.set $s_MONTH_COUNT (i32.const {k}))",
              f"(global.set $s_YEAR_LENGTH (i32.const {l}))"]
        body.extend(f"(i32.store (i32.const {a}) (i32.const {a+991}))" for a in guards)
        for cell,words in [("WS_LENGTHS",lengths),("FIRST",p.d.words(first))]:
            body.extend(f"(i32.store offset={4*j} (global.get $s_{cell}) (i32.const {v}))" for j,v in enumerate(words))
        body+=["(call $s_wp_build (global.get $s_N))",
               f"(call $s_choose (global.get $s_FIRST) (i32.const {step}) (global.get $s_N) (global.get $s_RESULT))"]
        values=[]
        for cell,x in [("N",count),("RESULT",rank)]:
            body.extend(f"(i32.load offset={4*j} (global.get $s_{cell}))" for j in range(len(p.d.words(x))))
            values+=p.d.words(x)
        if old:
            body.extend([f"(call $legacyChooseEachDaySeparately (i32.const {step}))",
                         "(drop (call $s_wf_unrank3 (global.get $s_RESULT)))"])
        else:
            body.append(f"(call $weavingPatch (i32.const {step}))")
            values.append(int(ghost==correct))
        for cell,arr in [("ghostWeave",ghost),("s_WF_OUT",closure if old else correct),
                         ("ghostQuota",[0]*k),("s_WS_LENGTHS",lengths),("s_FIRST",p.d.words(first))]:
            body.extend(f"(i32.load offset={4*j} (global.get ${cell}))" for j in range(len(arr)))
            values+=arr
        body.append("(call $s_wf_is_one (global.get $s_RESULT))")
        body.extend(f"(i32.load (i32.const {a}))" for a in guards)
        values.extend([1]+[a+991 for a in guards])
        expected[name]=values
        functions.append(f'  (func (export "{name}") (result '+" ".join(["i32"]*len(values))+
                         ")\n    "+"\n    ".join(body)+")")
    # El extremo 46×123 + 120 deja 5731 repeticiones tras abrir los meses.
    # Medir las direcciones de las filas reales sin materializar el tejido.
    mem="""  (func (export "reservas") (result i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32)
    (local $i i32)
    (global.set $s_MONTH_COUNT (i32.const 47))
    (global.set $s_YEAR_LENGTH (i32.const 5778))
    (loop $init
      (i32.store (i32.add (global.get $s_WS_LENGTHS) (i32.shl (local.get $i) (i32.const 2))) (i32.const 123))
      (local.set $i (i32.add (local.get $i) (i32.const 1)))
      (br_if $init (i32.lt_u (local.get $i) (i32.const 46))))
    (i32.store offset=184 (global.get $s_WS_LENGTHS) (i32.const 120))
    (call $s_wp_prepare_offsets)
    (global.get $s_WS_ROW_A)
    (call $s_ws_at (global.get $s_WS_ROW_A) (i32.add (call $s_ws_rmax (i32.const 47)) (i32.const 1)))
    (global.get $s_WS_ROW_B)
    (call $s_ws_at (global.get $s_WS_ROW_B) (i32.add (call $s_ws_rmax (i32.const 46)) (i32.const 1)))
    (global.get $s_FI_REMAIN)
    (global.get $s_WP_ARENA_START)
    (call $s_wp_slot (i32.const 47) (i32.const 5731))
    (i32.store offset=496 (global.get $s_GATE_OFFSETS) (i32.const 5208))
    (i32.store offset=500 (global.get $s_GATE_OFFSETS) (i32.const 5250))
    (i32.store offset=548 (global.get $s_GATE_OFFSETS) (i32.const 5754))
    (call $s_from_u64 (global.get $s_FI_BLOCK) (i64.const 17))
    (i32.load offset=496 (global.get $s_GATE_OFFSETS))
    (i32.load offset=500 (global.get $s_GATE_OFFSETS))
    (i32.load offset=548 (global.get $s_GATE_OFFSETS))
    (i32.sub (global.get $s_FI_BLOCK) (global.get $s_GATE_OFFSETS)))"""
    functions.append(mem)
    expected["reservas"]=([1000000,26312512,22500000,47287008,46000000,50000000,830640,5208,1,5754,500] if old else
                          [1400000,26712512,57000000,81787008,46000000,83000000,830640,5208,5250,5754,600])
    return q.overlay(source,functions),expected

def matrix():
    from functools import lru_cache
    from math import comb

    m=(1<<127)-1
    filas=[]
    cierres=[]

    def seleccionar(primera,paso,n):
        # Respuestas del anillo, empezando por la cifra de menor peso.
        espacio=1
        valor=1
        cifra=primera-1
        while espacio<n:
            valor+=espacio*cifra
            espacio*=m
            cifra=(cifra+paso)%m
        limite=(espacio//n)*n
        # Evitar que una muestra provoque una espera enorme en el selector real.
        saltos=0 if valor<=limite else (espacio+1-valor if paso>0 else valor-limite)
        assert 0<=saltos<=64
        aceptado=1+(valor-1+paso*saltos)%espacio
        assert 1<=aceptado<=limite
        return 1+(aceptado-1)%n

    def fantasma(largos,primera,paso):
        cupos=list(largos)
        palabra=[]
        for t in range(sum(largos)):
            j=(primera-1+paso*t)%m%len(cupos)
            while not cupos[j]:
                j=(j+1)%len(cupos)
            palabra.append(j+1)
            cupos[j]-=1
        assert not any(cupos)
        return palabra

    def familia(largos):
        # El estado completo indica qué meses aún no se abrieron y cuáles
        # ya se cerraron. Se permite abrir o cerrar solo en orden creciente.
        def opciones(resto):
            for i,c in enumerate(resto):
                if not c:
                    continue
                if i and c==largos[i] and resto[i-1]==largos[i-1]:
                    continue
                if i and c==1 and resto[i-1]:
                    continue
                yield i+1,resto[:i]+(c-1,)+resto[i+1:]

        @lru_cache(maxsize=None)
        def contar(resto):
            if not any(resto):
                return 1
            n=0
            for _,cola in opciones(resto):
                n+=contar(cola)
            return n

        def posicion(palabra):
            resto=largos
            rango=1
            for elegido in palabra:
                for mes,cola in opciones(resto):
                    if mes==elegido:
                        resto=cola
                        break
                    rango+=contar(cola)
                else:
                    return 0
            return rango if not any(resto) else 0

        def por_subconjuntos(resto,rango,n):
            # Diagnóstico paralelo del cierre histórico. Una vez abiertos
            # todos los meses se ordenan las posiciones del mes mayor y solo
            # después las de los demás, con la última posición impuesta.
            if not resto:
                assert rango==n==1
                return []
            if not resto[-1]:
                return por_subconjuntos(resto[:-1],rango,n)
            libres=sum(resto)-1
            unos=resto[-1]-1
            bloque,residuo=divmod(n,comb(libres,unos))
            assert residuo==0 and bloque>0
            indice,inferior=divmod(rango-1,bloque)
            bajos=iter(por_subconjuntos(resto[:-1],inferior+1,bloque))
            salida=[]
            for quedan in range(libres-1,-1,-1):
                ceros=comb(quedan,unos)
                if indice<ceros:
                    salida.append(next(bajos))
                else:
                    salida.append(len(resto))
                    indice-=ceros
                    unos-=1
            assert indice==unos==0 and next(bajos,None) is None
            return salida+[len(resto)]

        def resolver(rango):
            resto=largos
            palabra=[]
            cierre=None
            while any(resto):
                if cierre is None and resto[-1]<largos[-1]:
                    cierre=palabra+por_subconjuntos(resto,rango,contar(resto))
                for mes,cola in opciones(resto):
                    bloque=contar(cola)
                    if rango<=bloque:
                        palabra.append(mes)
                        resto=cola
                        break
                    rango-=bloque
                else:
                    raise AssertionError("Rango sin continuación admisible")
            assert rango==1 and cierre is not None
            return palabra,cierre

        n=contar(largos)
        if sum(largos)==252:
            casos=[(1,1),(m,1),(m//2,-1)]
        else:
            casos=[(1,1),(1,-1),(m,1),(n,-1),((n+1)//2,1),(m//2,-1)]
            if len(largos)==2:
                casos.append((m,-1))
            # Buscar una coincidencia real. Para esta fase del ciclo, sumar
            # múltiplos de N conserva el rango y puede recuperar el inicio.
            r=posicion(fantasma(largos,1,1))
            if r:
                for j in range(len(largos)):
                    primera=r+j*n
                    if (primera-1)%len(largos)==0:
                        casos.append((primera,1))
                        break
        assert len(set(casos))==len(casos)
        for primera,paso in casos:
            rango=seleccionar(primera,paso,n)
            antiguo=fantasma(largos,primera,paso)
            correcto,cierre=resolver(rango)
            assert posicion(correcto)==rango
            otro=posicion(cierre)
            assert 1<=otro<=n and (otro==rango)==(cierre==correcto)
            filas.append([list(largos),primera,paso,n,rango,antiguo,correcto])
            cierres.append([otro,cierre])
        contar.cache_clear()

    for largos in [(4,4),(4,6),(4,4,4),(4,5,6),(4,4,5,5),(6,5,4,6),(6,123,123)]:
        familia(largos)
    assert 30<=len(filas)<=45 and any(f[-1]==f[-2] for f in filas)
    assert any(f[-1]!=c[-1] for f,c in zip(filas,cierres))
    matrix.cierres=cierres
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
    result.update(etapa=48,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
