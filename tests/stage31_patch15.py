#!/usr/bin/env python3
"""PATCH15. Conservar la pregunta antigua positiva y corregir solo el signo negativo."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage30_discovery15 as d
from stage30_discovery15 import p,q

BASE="877f890c7aee9338f44f2e42465fe6b0099a3ae7"
PIN="e38548c9db7b99e1f767d47956d040c604e575cb"
PINS={**d.PINS,
      "tests/stage30_discovery15.py":"b94ce9fd9d7b648ef5ce3e36822aacd0635964c8",
      "artifacts/stage30-discovery15-acceptance-20261212.md":"cd8ae448ccce0cf6db02e7ffa10aebabfce2caa1",
      "artifacts/stage30-discovery15-expected-20261212.json":"59476750fff4a59c8ac6e3927cd0ea86456cc7c6"}


def delta(old):
    assert q.blob(old)==d.PIN
    text=old.decode()
    anchor="  (func $gate_gap_wide "
    start=text.index("    (local.set $signedMag ",text.index(anchor))
    end=text.index("    (call $sauce_wide ",start)
    body=text[start:end]
    assert body.count("$w_set_sign")==2
    legacy=("  ;; PATCH15. La consulta antigua siempre suma la magnitud. Se conserva para el lado positivo.\n"
            +d.LEGACY.replace("$qa15_antigua","$oldGateQuestionDay")+"\n")
    replacement="""    ;; Solo un paso negativo cambia de lado. F + (−|paso|) = F − |paso|.
    (if (i32.lt_s (local.get $signStep) (i32.const 0))
      (then
        (local.set $signedMag (call $w_copy (local.get $magnitude)))
        (call $w_set_sign (local.get $signedMag) (i32.const -1))
        (local.set $q (call $w_add_signed (local.get $f) (local.get $signedMag))))
      (else (local.set $q (call $oldGateQuestionDay (local.get $f) (local.get $magnitude)))))
"""
    assert text.count(body)==text.count(anchor)==1
    result=text.replace(body,replacement).replace(anchor,legacy+anchor)
    assert result.replace(legacy,"",1).replace(replacement,body,1)==text
    assert result.count("$oldGateQuestionDay")==2
    return result.encode()


def carry(out,source,run):
    functions=[]
    values={}
    for bits in (30,60):
        for sign,caller in [(1,"$forward_gap_for_index"),(-1,"$backward_gap_for_index")]:
            idx=sign*((1<<bits)-1)
            label=f"acarreo_{bits}_"+("positivo" if sign>0 else "negativo")
            values[label]=[42+d.ref.select(0,sign*(1<<bits),1,922),1,bits//30,1073741823]
            functions.append(f"""  (func (export "{label}") (result i32 i32 i32 i32)
    (local $i i32) (local $mark i32)
    (local.set $i (call $w_from_i64 (i64.const {idx})))
    (local.set $mark (global.get $W_HEAP))
    (call {caller} (local.get $i))
    (i32.eq (local.get $mark) (global.get $W_HEAP))
    (call $w_len (local.get $i))
    (call $w_limb (local.get $i) (i32.const 0)))""")
    (out/"acarreo.wat").write_text(q.overlay(source,functions),encoding="utf-8")
    wasm=str(out/"acarreo.wasm")
    run("compilar-acarreo",["wat2wasm",str(out/"acarreo.wat"),"-o",wasm])
    run("validar-acarreo",["wasm-validate",wasm])
    for name,want in values.items():
        run(name,["wasmkit","run",wasm,name],want)


def regress(out,source,run):
    carry(out,source,run)
    folder=out/"parche14"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    p.d.exercise(folder,source,False,run)
    run.__globals__["OUT"]=out
    p.regress(out,source,run)


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    raw=(q.ROOT/q.SRC).read_bytes()

    old=subprocess.check_output(["git","show",BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    assert raw==delta(old) and q.git("rev-parse","HEAD:"+q.SRC)==q.blob(raw)==PIN
    (out/"base.wat").write_bytes(old)
    result=d.probe(out,raw,False,run)
    regress(out,raw.decode(),run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=31,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
