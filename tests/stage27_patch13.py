#!/usr/bin/env python3
"""PATCH13. Rechazar antes del módulo y preservar las dos celdas del anillo."""
import json
from pathlib import Path
import subprocess
import sys
import stage26_discovery13 as d
from stage26_discovery13 import p,q

BASE="007045ddfb0fcb7ba55db446c14a556855b3dd59"
PIN="33dd85cf8d540bbee34e8362c2bb70c6816be52d"
PINS={**d.PINS,
      "tests/stage26_discovery13.py":"d1cc1db4d9fc794e870268489e3ec814cc1f2966",
      d.FIX:"97e15c396b6036d729ce17abeed96516490ef077",
      "artifacts/stage26-discovery13-acceptance-20261212.md":"caad7ae9877f4dcdf260b52116daf3ee2da7fc11"}


def delta(old):
    assert q.blob(old)==d.PIN
    text=old.decode()
    changes=[]
    def replace(a,b):
        nonlocal text
        assert text.count(a)==1
        text=text.replace(a,b)
        changes.append((a,b))
    start=text.index("  (func $ring_step_residue ")
    body=text[start:text.index("  (func $choose_922 ",start)]
    assert body.count("call $r_from_u64 ")==2
    replace(body, "  ;; PATCH13. La unidad cabe directamente. SAVE reutilizaría TMP5 y TMP6.\n"
            +body.replace("call $r_from_u64 ","call $from_u64 "))
    small="""  ;; Solo se llega aquí con x aceptado. Si x mod n es cero, el rango es n.
  (func $biasedLegacyPick32 (param $x i32) (param $n i32) (result i32)
    (local $rr i32)
    (local.set $rr (call $r_mod_small (local.get $x) (local.get $n)))
    (if (result i32) (i32.eqz (local.get $rr)) (then (local.get $n)) (else (local.get $rr))))

"""
    for fn,n in [("$choose_922","(i32.const 922)"),("$choose_small_n","(local.get $n)")]:
        start=text.index("  (func "+fn+" ")
        body=text[start:text.index("\n\n",start)]
        prefix=body.split("      (br $again)))")[0]+"      (br $again)))\n"
        assert prefix in body and body.count("call $ring_step_residue ")==1
        assert "call $r_mod_small (global.get $TMP5) "+n in body
        replace(body,(small if fn=="$choose_922" else "")+prefix.replace(" (local $rr i32)","")+
                "    (call $biasedLegacyPick32 (global.get $TMP5) "+n+"))")
    wide=d.LEGACY.replace("$qa13_directo","$biasedLegacyPick")
    start=text.index("  (func $s_choose_short ")
    body=text[start:text.index("\n\n",start)]
    prefix=body.split("    ;; rango =")[0]
    assert prefix.endswith("      (br $s_again)))\n")
    assert body.split("    ;; rango =")[1].split("\n",1)[1]==wide.split("\n",1)[1].rstrip().replace("(local.get $s_x)","(global.get $s_CUR)")
    replace(body,"  ;; PATCH13. El módulo de legado recibe la primera respuesta admitida.\n"+wide+"\n"+
            prefix+"    (call $biasedLegacyPick (global.get $s_CUR) (local.get $s_n) (local.get $s_dst)))")
    assert text.count("(call $biasedLegacyPick ")==1 and text.count("(call $biasedLegacyPick32 ")==2
    reverse=text
    for a,b in reversed(changes):
        assert reverse.count(b)==1
        reverse=reverse.replace(b,a)
    assert reverse==old.decode()
    return text.encode()


def witnesses(out,old,source,run):
    exported=d.diagnostics(old.decode())[1:]
    wat=q.overlay(source,exported)
    (out/"inversos.wat").write_text(wat,encoding="utf-8")
    wasm=str(out/"inversos.wasm")
    run("compilar-inversos",["wat2wasm",str(out/"inversos.wat"),"-o",wasm])
    run("validar-inversos",["wasm-validate",wasm])
    for name in ("inverso922","inversoN"):
        run(name,["wasmkit","run",wasm,name],[922])


def regress(out,source,run):
    folder=out/"sucesores"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    wat,values=p.d.prepare(source,"",p.NAME)
    (folder/"sonda.wat").write_text(wat,encoding="utf-8")
    (folder/"esperado.json").write_bytes((q.ROOT/p.d.FIX).read_bytes())
    wasm=str(folder/"sonda.wasm")
    run("compilar",["wat2wasm",str(folder/"sonda.wat"),"-o",wasm])
    run("validar",["wasm-validate",wasm])
    for name,want in values.items():
        run(name,["wasmkit","run",wasm,name],want)
    run.__globals__["OUT"]=out
    p.regress(out,source,run)


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    old=subprocess.check_output(["git","show",BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    raw=(q.ROOT/q.SRC).read_bytes()
    assert raw==delta(old) and q.git("rev-parse","HEAD:"+q.SRC)==q.blob(raw)==PIN
    (out/"base.wat").write_bytes(old)
    result=d.probe(out,raw,False,run)
    witnesses(out,old,raw.decode(),run)
    regress(out,raw.decode(),run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=27,base=BASE,inversos=[922,922],trampas=0)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
