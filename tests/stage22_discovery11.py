#!/usr/bin/env python3
"""DISCOVERY11. Comparar la copia de la ronda 46 con el orden de trabajo."""
from itertools import permutations
import json
import os
from pathlib import Path
import sys
import stage16_discovery08 as rango
import stage21_patch10 as p
from stage21_patch10 import d,q

BASE="f003f196108ae2fd707ec6adaa63ee9f24da780d"
PIN="e0cc499bffd7f1e847757a5f99e51049d7b5c84d"
PINS={**p.PINS,
      "tests/stage21_patch10.py":"063a0d22960c2776228053f3e31e401488263ea0",
      "artifacts/stage21-patch10-acceptance-20261212.md":"87f08b6b1d99052e11fbdc30e1f12a2073089ca6"}
FIX="artifacts/stage22-discovery11-expected-20261212.json"
ORDERS=list(permutations(range(6)))
GUARDS=[30716,30744,30780,30808,30844,30872,30996,31096]
SAVE=d.save


def order(x):
    return ORDERS[(x-1)%720]


def code(seq):
    return int("".join(str(x+1) for x in seq))


def oracle(counts):
    a,b,c,e,f=counts
    stones=[[17,29,43,71,101]]
    for i in range(2,47):
        w,y,s,m,r=stones[-1]
        stones.append([SAVE(w*w+3*y+i),SAVE(y*y+5*s+w),SAVE(s*s+7*m+y),
                       SAVE(m*m+11*r+s),SAVE(r*r+13*w+m)])
    drops={}
    for k in range(1,8):
        v=SAVE(a+b*(2*k+1)+c*(3*k+1)+e*(4*k+2)+f*(4*k+4)+sum(stones[k-1]))
        for j in range(7):
            v=SAVE(v*v+3*v+stones[k-1][j%5]+j+1)
        drops[1-k]=v
    bowls=[SAVE((a+b*k+c+e+f+prime**2)**2+k) for k,prime in enumerate([17,19,23,29,31,37],1)]
    grind=q.oracle()
    for i,row in enumerate(stones,1):
        u,v,w=[drops[i-j] for j in [1,3,7]]
        x=SAVE(sum(t*l for t,l in zip(row,counts))+u+3*v+5*w+i)
        for A,B,C,D,K in grind:
            x=SAVE(x*x+A*x+B*u+C*v+D*w+row[K-1])
        drops[i]=x
        old=bowls.copy()
        ids=order(x)
        for j,k in enumerate(ids):
            left,right=old[ids[j-1]],old[ids[(j+1)%6]]
            y=SAVE(x*x+row[j]*old[k]+(2*j+3)*i) if j<3 else 0
            z=old[k]+2*left+3*right+y+x+row[j%5]
            bowls[k]=SAVE(z*z+5*left*right+i*(j+1))
    trace=[]
    for i in range(1,13):
        old=bowls.copy()
        s=SAVE(sum(old)+149*i)
        seq=order(s)
        trace.append(code(seq))
        for j,k in enumerate(seq):
            left,right=old[seq[j-1]],old[seq[(j+1)%6]]
            z=old[k]+3*left+5*right+s+i+(j+1)**2
            bowls[k]=SAVE(z*z+7*left*right)
    return dict(cuentas=counts,gota46=drops[46],orden46=code(ids),posteriores=trace,cuencos=bowls)


def matrix():
    inputs=[[1,2,3,5,7],[17,29,43,71,101],[d.M]*5,[263,2,3,5,7]]
    rows=[oracle(v) for v in inputs]
    assert all(r["orden46"]!=r["posteriores"][-1] for r in rows[:3])
    assert rows[-1]["orden46"]==rows[-1]["posteriores"][-1]
    assert any(v!=rows[-1]["orden46"] for v in rows[-1]["posteriores"])
    return rows


def prepare(source):
    rows=matrix()
    assert json.loads((q.ROOT/FIX).read_bytes())==rows
    helper=rango.helpers()
    saved=helper.replace("$qa08_codigo","$qa11_copia")
    for j in range(6):
        saved=saved.replace(f"(i32.const {30720+4*j})",f"(i32.const {30784+4*j})")
    a=source.index("  (func $post_stir12\n")
    b=source.index("  (func $next46 ",a)
    post=source[a:b]
    mark="      (call $commit_next_bowls)\n"
    assert post.count(mark)==1 and "$ORDER46" not in post
    capture="""      (i32.store (i32.add (i32.const 30992) (i32.mul (local.get $stir) (i32.const 8))) (call $qa08_codigo))
      (i32.store (i32.add (i32.const 30996) (i32.mul (local.get $stir) (i32.const 8))) (call $qa11_copia))
"""
    traced=post.replace("$post_stir12","$qa11_traza").replace(mark,mark+capture)
    assert traced.replace(capture,"").replace("$qa11_traza","$post_stir12")==post
    functions=[helper,saved,traced]
    expected={}
    for i,r in enumerate(rows):
        for tracing in [True,False]:
            label=("traza_" if tracing else "control_")+str(i)
            body=["(call $init_m)"]+[f"(i32.store (i32.const {g}) (i32.const {g+800000}))" for g in GUARDS]
            for j,v in enumerate(r["cuentas"]):
                body+=d.put(f"(i32.const {24576+64*j})",v)
            body+=["(call $build_stones)","(call $build_hidden)","(call $build_visible)",
                   "(call $initial_bowls)","(call $apply_drops)"]
            body+=d.guard("(call $drop (i32.const 46))",r["gota46"])
            body+=["(call $qa08_codigo)","(call $qa11_copia)"]
            out=[r["orden46"]]*2
            if tracing:
                body.append("(call $qa11_traza)")
                for j,c in enumerate(r["posteriores"]):
                    body.extend([f"(i32.load (i32.const {31000+8*j}))",f"(i32.load (i32.const {31004+8*j}))"])
                    out.extend([c,r["orden46"]])
            else:
                body.append("(call $post_stir12)")
            body+=["(call $qa08_codigo)","(call $qa11_copia)"]
            out+=[r["posteriores"][-1],r["orden46"]]
            for j,v in enumerate(r["cuencos"]):
                body+=d.read(f"(i32.const {28672+64*j})")
                out+=d.words(v)
            body+=[f"(i32.load (i32.const {g}))" for g in GUARDS]
            out+=[g+800000 for g in GUARDS]
            expected[label]=out
            functions.append(f'  (func (export "{label}") (result '+" ".join(["i32"]*len(out))+")\n    "+
                             "\n    ".join(body)+")")
    return q.overlay(source,functions),expected


def probe(out,raw,run):
    wat,values=prepare(raw.decode())
    (out/"dut.wat").write_bytes(raw)
    (out/"sonda.wat").write_text(wat,encoding="utf-8")
    (out/"esperado.json").write_bytes((q.ROOT/FIX).read_bytes())
    for name in ("dut","sonda"):
        run("compilar-"+name,["wat2wasm",str(out/(name+".wat")),"-o",str(out/(name+".wasm"))])
        run("validar-"+name,["wasm-validate",str(out/(name+".wasm"))])
    for name,want in values.items():
        run(name,["wasmkit","run",str(out/"sonda.wasm"),name],want)
    changes=sum(n!=r["orden46"] for r in matrix() for n in r["posteriores"])
    return dict(head=os.environ["GITHUB_SHA"],blob=q.blob(raw),casos=4,controles_finales=1,
                divergencias_finales=3,lecturas_distintas=changes,lecturas_de_copia=48,
                centinelas=8,fuentes=56,registros=56,native="PASS",aceptacion="PENDIENTE")


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    q.check(q.ROOT,q.SRC,PIN,BASE)
    assert q.git("rev-parse","HEAD:"+FIX)==q.blob((q.ROOT/FIX).read_bytes())
    raw=(q.ROOT/q.SRC).read_bytes()
    result=probe(out,raw,run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=22,base=BASE,divergencia="RED_RECONSTRUIDO")
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
