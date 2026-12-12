#!/usr/bin/env python3
"""Regresión de control de flujo del anexo §10, sin cambio de etapa."""
from pathlib import Path
import json
import subprocess
import sys
import stage33_patch16 as p
from stage33_patch16 import q

BASE="377dd703db4bede31f29336ea180acca48752fe6"
PIN="eb41002b77d0dcccc64a89fcdb46467a192d7547"
PINS={**p.PINS,
      "tests/stage33_patch16.py":"d58832625afd855c07db0ddbe2ba6ba09927f1a8",
      "artifacts/stage33-patch16-acceptance-20261212.md":"8dc27d8b8ffd7a7e4d145043395daf9a692a5b82"}


def delta(raw):
    assert q.blob(raw)==p.PIN
    text=raw.decode()
    start=text.index("    ;; Solo un paso negativo",text.index("  (func $gate_gap_wide "))
    end=text.index("    (call $sauce_wide ",start)
    old=text[start:end]
    first="    (local.set $q (call $oldGateQuestionDay (local.get $f) (local.get $magnitude)))\n"
    new=("    ;; Anexo §10. Calcular siempre la consulta antigua y sustituirla solo en el lado negativo.\n"+
         first+old[old.index("    (if "):old.index("\n      (else")]+")\n")
    assert old.count("call $oldGateQuestionDay ")==1 and text.count(old)==1
    result=text.replace(old,new)
    assert result.replace(new,old)==text and new.index("$oldGateQuestionDay")<new.index("(if ")<new.index("$w_add_signed")
    return result.encode()


def regress(out,source,run):
    folder=out/"parche15"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    p.p.d.exercise(folder,source,False,run)
    p.p.carry(folder,source,run)
    run.__globals__["OUT"]=out
    folder=out/"parche14"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    p.p.p.d.exercise(folder,source,False,run)
    run.__globals__["OUT"]=out
    p.p.p.regress(out,source,run)


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    raw=(q.ROOT/q.SRC).read_bytes()
    old=subprocess.check_output(["git","show",BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    assert raw==delta(old) and q.git("rev-parse","HEAD:"+q.SRC)==q.blob(raw)==PIN
    (out/"base.wat").write_bytes(old)
    result=p.d.probe(out,raw,False,run)
    regress(out,raw.decode(),run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=33,base=BASE,control="Anexo 10")
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
