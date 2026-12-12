#!/usr/bin/env python3
"""DISCOVERY13. Rechazo corto, módulo sin filtrar y estado compartido."""
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import sys
import stage25_patch12 as p
import stage20_discovery10 as w
from stage25_patch12 import q

BASE="f09d283c4fc3d03f76e2d85df2a8b28bbfdb931d"
PIN="5bcc7dd43df88e700adaa71ac14f278109f13506"
PINS={**p.PINS,
      "tests/stage25_patch12.py":"aad9de4a50b1f5a64be9d75e423462f611e8d5c3",
      "artifacts/stage25-patch12-acceptance-20261212.md":"08c00e8567c1c85129ad9a5258f6db15f651767c"}
FIX="artifacts/stage26-discovery13-expected-20261212.json"
M=w.M
LEGACY="""  (func $qa13_directo (param $s_x i32) (param $s_n i32) (param $s_dst i32)
    (call $s_sub_small (global.get $s_TMP0) (local.get $s_x) (i32.const 1))
    (call $s_divmod_q_lt_m (global.get $s_Q) (global.get $s_R) (global.get $s_TMP0) (local.get $s_n))
    (call $s_add_small (local.get $s_dst) (global.get $s_R) (i32.const 1)))
"""
GUARDS=[25596,25664,65532,149440-4]


def matrix():
    rows=[]
    for n in [1,2,3,6,47,123,922,5778,2**30-1,2**31-1,M//2,M-1,M]:
        limit=M//n*n
        for x in sorted({v for v in [1,n,limit-1,limit,limit+1,limit+2,M-1,M] if 1<=v<=M}):
            for step in [1,-1]:
                cur=x
                hops=0
                while cur>limit:
                    cur=(cur+step-1)%M+1
                    hops+=1
                    assert hops<=379
                rows.append([n,x,step,limit,hops,cur,1+(x-1)%n,1+(cur-1)%n])
    return rows


def diagnostics(source):
    # Las referencias originales quedan intactas. El testigo auxiliar devuelve
    # las celdas tras la propia conversión y antes de intentar la resta.
    start=source.index("  (func $ring_step_residue ")
    body=source[start:source.index("  (func $choose_922 ",start)]
    setup="(call $r_from_u64 (global.get $TMP7) (i64.const 1))"
    assert body.count(setup)==1 and "(call $sub (local.get $x) (local.get $x) (global.get $TMP7))" in body
    prefix=source.split("    ;; limit = M - (M mod 922).\n")[1].split("    (block $accept",1)[0]
    prefix=prefix.replace("(local.get $first)","(global.get $M)")
    readings=w.read("(global.get $TMP5)")+w.read("(global.get $TMP6)")
    trace=prefix+"\n"+"\n".join(readings+[setup]+readings+w.read("(global.get $TMP7)"))
    functions=['  (func (export "testigo") (result '+" ".join(["i32"]*30)+') (local $rem i32)\n    (call $init_m)\n'+trace+")"]
    for name,op in [("inverso922","(call $choose_922 (global.get $M) (i32.const -1))"),
                    ("inversoN","(call $choose_small_n (global.get $M) (i32.const -1) (i32.const 922))")]:
        functions.append(f'  (func (export "{name}") (result i32) (call $init_m) {op})')
    return functions


def prepare(source,old):
    rows=matrix()
    assert rows==json.loads((q.ROOT/FIX).read_bytes())
    functions=[LEGACY]+diagnostics(source) if old else []
    expected={}
    if old:
        expected["testigo"]=w.words(M)+w.words(M-221)+w.words(0)+w.words(1)+w.words(1)
    for index in range(0,len(rows),2):
        label=f"seleccion_{index:03}"
        body=["(call $init_m)","(call $s_init_constants)"]
        body.extend(f"(i32.store (i32.const {a}) (i32.const {a+500000}))" for a in GUARDS)
        values=[]
        def observe(ptr,val):
            body.extend(w.read(ptr))
            values.extend(w.words(val))
        for n,x,step,limit,hops,cur,legacy,answer in rows[index:index+2]:
            body+=w.put("(global.get $s_FIRST)",x)+w.put("(global.get $s_N)",n)
            # El acceso sin filtro pertenece solo a la sonda de descubrimiento.
            if old:
                body.append("(call $qa13_directo (global.get $s_FIRST) (global.get $s_N) (global.get $s_RESULT))")
                observe("(global.get $s_RESULT)",legacy)
            body.append(f"(call $s_choose_short (global.get $s_FIRST) (i32.const {step}) (global.get $s_N) (global.get $s_RESULT))")
            observe("(global.get $s_LIMIT)",limit)
            observe("(global.get $s_CUR)",cur)
            observe("(global.get $s_RESULT)",answer)
            body+=w.guard("(global.get $s_FIRST)",x)+w.guard("(global.get $s_N)",n)
            # Casos inversos rechazados del candidato antiguo en procesos aislados.
            if n<=2**31-1 and not (old and step==-1 and hops):
                body+=w.put("(i32.const 25600)",x)
                for fn in (["$choose_small_n","$choose_922"] if n==922 else ["$choose_small_n"]):
                    extra=f" (i32.const {n})" if fn=="$choose_small_n" else ""
                    body.append(f"(call {fn} (i32.const 25600) (i32.const {step}){extra})")
                    values.append(answer)
                    observe("(global.get $TMP5)",cur)
                    observe("(global.get $TMP6)",1 if old and hops else limit)
                    body+=w.guard("(i32.const 25600)",x)
        body.extend(f"(i32.load (i32.const {a}))" for a in GUARDS)
        values.extend(a+500000 for a in GUARDS)
        expected[label]=values
        functions.append(f'  (func (export "{label}") (result '+" ".join(["i32"]*len(values))+")\n    "+
                         "\n    ".join(body)+")")
    return q.overlay(source,functions),expected


def trap(out,name):
    def cap():
        resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3))
        resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    argv=["wasmkit","run",str(out/"sonda.wasm"),name]
    proc=subprocess.run(argv,timeout=30,preexec_fn=cap,capture_output=True)
    (out/(name+".stdout")).write_bytes(proc.stdout)
    (out/(name+".stderr")).write_bytes(proc.stderr)
    evidence=dict(nombre=name,salida=proc.returncode,comando=argv)
    (out/(name+".json")).write_text(json.dumps(evidence)+"\n")
    print(name,proc.returncode,proc.stderr[:300],flush=True)
    return proc.returncode==1 and not proc.stdout and b"unreachable" in proc.stderr.lower()


def probe(out,raw,old,run):
    wat,values=prepare(raw.decode(),old)
    (out/"dut.wat").write_bytes(raw)
    (out/"sonda.wat").write_text(wat,encoding="utf-8")
    (out/"esperado.json").write_bytes((q.ROOT/FIX).read_bytes())
    for name in ("dut","sonda"):
        run("compilar-"+name,["wat2wasm",str(out/(name+".wat")),"-o",str(out/(name+".wasm"))])
        run("validar-"+name,["wasm-validate",str(out/(name+".wasm"))])
    for name,want in values.items():
        run(name,["wasmkit","run",str(out/"sonda.wasm"),name],want)
    if old:
        results=[trap(out,name) for name in ("inverso922","inversoN")]
        assert all(results)
    rows=matrix()
    return dict(head=os.environ["GITHUB_SHA"],blob=q.blob(raw),casos=len(rows),
                rechazos=sum(r[4]>0 for r in rows),divergencias_modulo=sum(r[-1]!=r[-2] for r in rows),
                controles=sum(r[-1]==r[-2] for r in rows),grupos=len(values),centinelas=4,
                fuentes=56,registros=56,aceptacion="PENDIENTE")


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    q.check(q.ROOT,q.SRC,PIN,BASE)
    assert q.git("rev-parse","HEAD:"+FIX)==q.blob((q.ROOT/FIX).read_bytes())
    raw=(q.ROOT/q.SRC).read_bytes()
    result=probe(out,raw,True,run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=26,base=BASE,native="RED_DUT_INVERSO",trampas=2)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
