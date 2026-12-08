#!/usr/bin/env python3
"""Puerta acotada DISCOVERY05: inversión histórica real, sin PATCH05."""
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = "src/calendar_production.wat"
ANCHOR = "db4c5a685d47c774b19a59a25565c444eee71e5c"
FIX = "artifacts/stage10-discovery05-hidden-expected-20261208.json"
M = (1 << 127) - 1
MASK = (1 << 30) - 1
OUT = Path(sys.argv[1]).resolve()
OUT.mkdir(parents=True, exist_ok=False)
GUARDS = [(25080, 324508639), (25084, 610839776), (25536, 826366246), (25540, 104438169)]

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)

def blob(b):
    return hashlib.sha1(("blob %d\0" % len(b)).encode() + b).hexdigest()

def save(x):
    return 1 + (x - 1) % M

def words(x):
    return [(x.bit_length() + 29) // 30] + [(x >> (30*j)) & MASK for j in range(5)]

def cell(p):
    return [f"(call $len {p})"] + [f"(if (result i32) (i32.gt_u (call $len {p}) (i32.const {j})) (then (call $limb {p} (i32.const {j}))) (else (i32.const 0)))" for j in range(5)]

def const(n):
    return f"(i32.const {n})"

def addr(kind, *idx):
    return "(call $" + kind + " " + " ".join(map(const, idx)) + ")"

def run(label, args, expected=None):
    def cap():
        resource.setrlimit(resource.RLIMIT_AS, (1024**3, 1024**3))
    try:
        p = subprocess.run(args, capture_output=True, timeout=30, preexec_fn=cap)
        rc, stdout, stderr = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        rc, stdout, stderr = 124, e.stdout or b"", e.stderr or b""
    (OUT / (label+".stdout")).write_bytes(stdout)
    (OUT / (label+".stderr")).write_bytes(stderr)
    actual = None
    if expected is not None:
        actual = [int(x) for x in re.findall(rb"(?:I32|i32|WasmTypes\.Value\.i32)\((-?\d+)\)", stdout)]
    ok = rc == 0 and not stderr and (expected is None or actual == expected)
    record = dict(etiqueta=label, comando=list(map(str,args)), salida=rc,
                  esperado=expected, observado=actual, correcto=ok)
    with (OUT/"casos.jsonl").open("a") as f:
        f.write(json.dumps(record)+"\n")
    print(label, rc, ok, flush=True)
    if not ok:
        raise SystemExit("DISCOVERY05: "+label)
    return actual

def reverse_table(s):
    pattern = r'(?m)^  \(data \(i32.const 32000\)\n((?:    "[^"\n]+"\n){6}    "[^"\n]+")\)'
    match = re.search(pattern, s)
    assert match
    return s[:match.start(1)] + "\n".join(reversed(match.group(1).splitlines())) + s[match.end(1):]

def reverse_store(s, undo=False):
    i=s.index("  (func $build_hidden\n")
    j=s.index("  (func $prior ",i)
    x="(call $hidden (local.get $k))"
    y="(call $hidden (i32.sub (i32.const 8) (local.get $k)))"
    if undo:
        x,y=y,x
    t=s[i:j]
    assert t.count(x)==4 and y not in t
    return s[:i]+t.replace(x,y)+s[j:]

def probe(s, cases, stones):
    funcs=[]
    for c in cases:
        body=["(call $init_m)", "(call $build_stones)"]
        counts=list(map(int,c["cuentas"]))
        for k,v in enumerate(counts,1):
            p=addr("count",k)
            n,*ws=words(v)
            body.append(f"(call $set_len {p} {const(n)})")
            for j,w in enumerate(ws):
                body.append(f"(call $set_limb {p} {const(j)} {const(w)})")
        body += [f"(i32.store {const(p)} {const(v)})" for p,v in GUARDS]
        body.append("(call $build_hidden)")
        expr=[]
        for k in range(1,8):
            expr += cell(addr("hidden",k))
        for k in range(1,8):
            expr += cell(addr("prior",1,k))
        expr += [f"(i32.load {const(32000+4*j)})" for j in range(28)]
        expr += [f"(i32.load {const(p)})" for p,v in GUARDS]
        # Las cuentas y todas las piedras deben sobrevivir sin mutación.
        checks=[]
        for k,v in enumerate(counts,1):
            n,*ws=words(v)
            checks += [f"(i32.eq {a} {const(b)})" for a,b in zip(cell(addr("count",k))[:n+1],[n]+ws[:n])]
        for i,row in enumerate(stones,1):
            for k,v in enumerate(row,1):
                n,*ws=words(v)
                checks += [f"(i32.eq {a} {const(b)})" for a,b in zip(cell(addr("stone",i,k))[:n+1],[n]+ws[:n])]
        body.append("(local.set $ok (i32.const 1))")
        body += [f"(local.set $ok (i32.and (local.get $ok) {x}))" for x in checks]
        expr.append("(local.get $ok)")
        funcs.append(f'  (func (export "qa_hidden_{c["caso"]}") (result {" ".join(["i32"]*len(expr))}) (local $ok i32)\n    '+"\n    ".join(body+expr)+")")
    suffix="\n"+"\n".join(funcs)+"\n"
    t=s.rstrip()
    assert t.endswith(")")
    return t[:-1]+suffix+")"+s[len(t):], suffix

def main():
    assert git("rev-parse","HEAD").decode().strip()==os.environ["GITHUB_SHA"]
    assert not git("status","--porcelain")
    anchor=git("show",ANCHOR+":"+SRC)
    candidate=(ROOT/SRC).read_bytes()
    assert blob(anchor)=="1caa54554edd12c5db994ea4a0cddbc85f347599"
    assert blob(candidate)==git("rev-parse","HEAD:"+SRC).decode().strip()
    a,b=anchor.decode(),candidate.decode()
    assert reverse_store(reverse_table(a))==b
    assert reverse_table(reverse_store(b,True))==a
    assert "(call $build_hidden)" in b[b.index("  (func $sauce_wide"):]
    fixture=(ROOT/FIX).read_bytes()
    assert blob(fixture)=="666c3e89df4a4a310185e1bb103f9b71d39a1b7f"
    f=json.loads(fixture)
    stones=[[17,29,43,71,101]]
    for i in range(2,47):
        w,x,y,z,r=stones[-1]
        stones.append([save(w*w+3*x+i),save(x*x+5*y+w),save(y*y+7*z+x),save(z*z+11*r+y),save(r*r+13*w+z)])
    assert stones[:7]==[list(map(int,r)) for r in f["piedras"]]
    coeff=[[2*k+1,3*k+1,4*k+2,4*k+4] for k in range(1,8)]
    assert coeff==[list(map(int,r)) for r in f["coeficientes"]]
    modes=[("ancla",a,"normativo",False),("candidato",b,"legado_ambas_inversiones",True),
           ("solo_coeficientes",reverse_table(a),"coeficientes_invertidos",True),
           ("solo_almacenamiento",reverse_store(a),"almacenamiento_invertido",False)]
    for c in f["casos"]:
        counts=list(map(int,c["cuentas"]))
        for inv in (False,True):
            vals=[]
            for k,row in enumerate(stones[:7]):
                co=coeff[6-k if inv else k]
                v=save(counts[0]+sum(x*y for x,y in zip(counts[1:],co))+sum(row))
                for g,t in enumerate([0,1,2,3,4,0,1],1):
                    v=save(v*v+3*v+row[t]+g)
                vals.append(v)
            keys=("coeficientes_invertidos","legado_ambas_inversiones") if inv else ("normativo","almacenamiento_invertido")
            assert vals==list(map(int,c[keys[0]]))
            assert vals[::-1]==list(map(int,c[keys[1]]))
    assert sum(len(c["divergencias"]) for c in f["casos"])==18
    assert sum(len(c["divergencias_coeficientes"]) for c in f["casos"])==12
    assert sum(len(c["divergencias_almacenamiento"]) for c in f["casos"])==18
    (OUT/"ancla.wat").write_bytes(anchor)
    (OUT/"candidato.wat").write_bytes(candidate)
    (OUT/"oraculo.json").write_bytes(fixture)
    run("compilar-rastreado",["wat2wasm",str(ROOT/SRC),"-o",str(OUT/"rastreado.wasm")])
    run("validar-rastreado",["wasm-validate",str(OUT/"rastreado.wasm")])
    suffix0=None
    for name,s,key,inv in modes:
        overlay,suffix=probe(s,f["casos"],stones)
        if suffix0 is None:
            suffix0=suffix
        assert suffix==suffix0
        path=OUT/(name+".wat")
        path.write_text(overlay)
        wasm=OUT/(name+".wasm")
        run(name+"-compilar",["wat2wasm",str(path),"-o",str(wasm)])
        run(name+"-validar",["wasm-validate",str(wasm)])
        for c in f["casos"]:
            # Miembros fuera de la longitud activa no son parte del valor.
            vals=list(map(int,c[key]))
            expected=[v for x in vals for v in words(x)]*2
            expected += [v for row in (coeff[::-1] if inv else coeff) for v in row]
            expected += [v for _,v in GUARDS]+[1]
            run(name+"-"+str(c["caso"]),["wasmkit","run",str(wasm),"qa_hidden_"+str(c["caso"])],expected)
    # Retener evidencia Stage01 sin repetir invocaciones ya aceptadas.
    mat=json.loads((ROOT/"artifacts/stage02-stage01-regression-matrix-20261206.json").read_bytes())
    assert len(mat["rows"])==56
    for row in mat["rows"]:
        assert git("rev-parse","HEAD:"+row["source"]).decode().strip()==row["current_blob"]
        assert git("rev-parse","HEAD:"+row["record"]).decode().strip()==row["record_blob"]
    result=dict(proyecto="PC-BRANCH-WAT-SPANISH",etapa=10,sha=os.environ["GITHUB_SHA"],
        arbol=git("rev-parse","HEAD^{tree}").decode().strip(),blob_candidato=blob(candidate),
        blob_ancla=blob(anchor),delta_inverso_exacto=True,sondas_identicas=True,
        legado_exacto=21,divergencias_normativas=18,controles=3,
        coeficientes_exacto=21,almacenamiento_exacto=21,ancla_exacta=21,
        stage01_fuentes=56,stage01_registros=56,stage10_aceptada=False)
    (OUT/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    assert not git("status","--porcelain")
if __name__=="__main__":
    main()
