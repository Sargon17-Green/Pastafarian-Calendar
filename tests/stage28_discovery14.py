#!/usr/bin/env python3
"""DISCOVERY14. Comprobar el despacho y el rechazo de la selección amplia."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage27_patch13 as p
from stage27_patch13 import q

BASE="842705f59e3bdff1edf4980c3eaf0f9e83946a54"
PIN="33dd85cf8d540bbee34e8362c2bb70c6816be52d"
PINS={**p.PINS,
      "tests/stage27_patch13.py":"ae4cd429ddce76e5396d787a6d2ea181da1e53f4",
      "artifacts/stage27-patch13-acceptance-20261212.md":"e00c3b628cf75411fd3af700dd6aa52f9c6e8236"}
FIX="artifacts/stage28-discovery14-expected-20261212.json"
M=2**127-1


def matrix():
    samples=[(n,x,s) for n in (1,922,M-1,M,M+1,M*M-1,M*M,M*M+1,M**3,M**4,M**6)
             for x in (1,2,M//2,M-1,M) for s in (1,-1)]
    samples += [(M*M-2,M-1,1),(M*M-5,M-1,1)]
    for k in (2,3,4,6):
        top=sum(((-j)%M)*M**j for j in range(k))+1
        samples.extend((top-h,1,-1) for h in [0,1,3,17,127])
    samples += [((M*M-3)//2,M-1,1),((M*M-M)//2,1,-1)]
    cases=[]
    for n,x,s in samples:
        k=1
        while M**k<n:
            k+=1
        space=M**k
        limit=space//n*n
        digits=[(x-1+s*j)%M for j in range(k)]
        initial=1+sum(u*M**j for j,u in enumerate(digits))
        if initial>limit and (space-initial+1 if s==1 else initial-limit)>512:
            raise ValueError((n,x,s))
        wide=initial
        hops=0
        while wide>limit:
            wide=1+(wide-1+s)%space
            hops+=1
        cursor=wide if k==1 else 1+(x-1+k*s)%M
        cases.append([n,x,s,k,space,limit,initial,hops,wide,1+(wide-1)%n,cursor,M//n*n])
    assert len({tuple(r[:3]) for r in cases})==len(cases)
    return cases


def summary():
    rows=matrix()
    return dict(casos=len(rows),cortos=sum(r[3]==1 for r in rows),
                amplios=sum(r[3]>1 for r in rows),rechazos_amplios=sum(r[3]>1 and r[7]>0 for r in rows),
                maximo_de_pasos=max(r[7] for r in rows),limites_nulos=sum(r[-1]==0 for r in rows))


def words(x):
    v=[]
    while x:
        x,t=divmod(x,2**30)
        v.append(t)
    return [len(v)]+v


def prepare(source,old):
    rows=matrix()
    assert rows==json.loads((q.ROOT/FIX).read_bytes())
    functions=[]
    expected={}
    if old:
        # El prefijo del selector corto real basta para verificar que su límite
        # no acepta ninguna respuesta si N>M. Nunca se ejecuta ese bucle.
        prefix=source.split("  (func $s_choose_short ",1)[1].split("    (call $s_copy (global.get $s_CUR)",1)[0]
        prefix=prefix[prefix.index("    (call $s_divmod_q_lt_m"):]
        assert prefix.count("(call ")==2 and "(global.get $s_LIMIT)" in prefix
        functions.append("  (func $qa14_limite (param $s_n i32)\n"+prefix+"  )")
    for i,(n,x,s,k,space,limit,initial,hops,wide,rank,cursor,legacy) in enumerate(rows):
        name=f"amplio_{i:03}"
        body=["(call $s_init_constants)"]
        want=[]
        def write(key,value):
            body.extend(f"(i32.store offset={4*j} (global.get $s_{key}) (i32.const {v}))"
                        for j,v in enumerate(words(value)))
        def read(key,value):
            body.extend(f"(i32.load offset={4*j} (global.get $s_{key}))" for j in range(len(words(value))))
            want.extend(words(value))
        for a in (65532,149436):
            body.append(f"(i32.store (i32.const {a}) (i32.const {a+800000}))")
        write("FIRST",x)
        write("N",n)
        write("SPACE",17)
        write("WIDE",19)
        if old:
            body.append("(call $qa14_limite (global.get $s_N))")
            read("LIMIT",legacy)
        if i>=len(rows)-2:
            # Dos integraciones de sello 32 con cociente 2 y orden 1..6.
            b=(x-214**2-32)*pow(179,-1,M)%M
            c=1 if s==1 else 2
            assert (214**2+179*b+32-1)%M+1==x
            assert ((1+((x+226)**2+193*x+197*c-1)%M)%2)*2-1==s
            body+=["(call $init_m)","(call $from_u64 (call $drop (i32.const 46)) (i64.const 1))",
                   "(call $order_from_drop (call $drop (i32.const 46)))",
                   "(if (i32.eqz (call $tryOrderAt46Latch (i32.const 46))) (then unreachable))"]
            for pos,v in enumerate((1,b,c),4):
                body+=p.d.w.put(f"(call $bowl (i32.const {pos}))",v)
            write("FIRST",33)
            body.append("(call $s_select_family (i32.const 4) (i32.const 32) (global.get $s_N) (global.get $s_RESULT))")
        else:
            body.append(f"(call $s_choose (global.get $s_FIRST) (i32.const {s}) (global.get $s_N) (global.get $s_RESULT))")
        for key,val in (("FIRST",x),("N",n),("LIMIT",limit),("CUR",cursor),("RESULT",rank),
                        ("SPACE",space if k>1 else 17),("WIDE",wide if k>1 else 19)):
            read(key,val)
        if k>1:
            read("WEIGHT",M**(k-1))
            read("DIGIT",(x-1+(k-1)*s)%M)
        body.extend(["(i32.load (i32.const 65532))","(i32.load (i32.const 149436))"])
        want.extend([865532,949436])
        expected[name]=want
        functions.append(f'  (func (export "{name}") (result '+" ".join(["i32"]*len(want))+")\n    "+
                         "\n    ".join(body)+")")
    return q.overlay(source,functions),expected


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
    result.update(etapa=28,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
