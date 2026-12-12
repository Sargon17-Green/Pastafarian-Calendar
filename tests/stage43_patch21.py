#!/usr/bin/env python3
"""PATCH21. Aplicar la puerta obligatoria al recuento y al recorrido de composiciones."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage42_discovery21 as d
from stage42_discovery21 import p,q

BASE="85c00a1eb190f8aec67711920dfe05c8e1d0c90e"
PIN="bca5f60eb5bfdfada9f7d1f3584b13c89ed42051"
PINS={**d.PINS,
      "tests/stage42_discovery21.py":"214a70d74b54ab5371850b1ad04447d0dcb13f79",
      "artifacts/stage42-discovery21-acceptance-20261212.md":"e7643883da3cf9a1aa7ebd709307390ecc2b979c",
      "artifacts/stage42-discovery21-expected-20261212.json":"c491492474766867e2dd0a2f9d241d3b1d8ae40d"}


def delta(old):
    assert q.blob(old)==d.PIN
    source=old.decode()
    key="  (func $s_fi_cutlet_suffix_count\n"
    start=source.index(key)
    end=source.index("\n\n",start)
    body=source[start:end]
    changes=[]
    patch=body
    for u in (1,2):
        original=f"(call $s_binomial (i32.sub (local.get $s_rem) (i32.const {u})) (i32.sub (local.get $s_slots) (i32.const {u})) (local.get $s_dst))"
        a,b="(local.get $s_rem)","(local.get $s_slots)"
        if u==2:
            a=f"(i32.sub {a} (i32.const 1))"
            b=f"(i32.sub {b} (i32.const 1))"
        call=f"(call $legacyPositiveCompositions {a} {b} (local.get $s_dst))"
        assert patch.count(original)==1
        patch=patch.replace(original,call)
        changes.append((original,call))
    note="""  ;; PATCH21. El legado olvida el corte que exige el día de cálculo.
  ;; Si falta un corte interior, fijarlo deja G−2 posiciones libres para
  ;; K−2 cortes. Si ya se visitó o no se exige, se usa la familia completa.
"""
    result=source[:start]+d.LEGACY+"\n"+note+patch+source[end:]
    assert result.count("(call $legacyPositiveCompositions ")==2
    assert result.count("(call $s_fi_cutlet_suffix_count\n")==2
    reverse=result.replace(d.LEGACY+"\n"+note,"",1)
    for a,b in changes:reverse=reverse.replace(b,a)
    assert reverse==source
    return result.encode()


def regress(out,source,run):
    folder=out/"parche20"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    p.d.exercise(folder,source,False,run)
    p.trace(folder,source,run)
    run.__globals__["OUT"]=out
    folder=out/"parche19"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    p.p.d.exercise(folder,source,False,run)
    p.integration(folder,source,run)
    run.__globals__["OUT"]=out
    folder=out/"parche18"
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
    result=d.probe(out,raw,False,run)
    regress(out,raw.decode(),run)
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    result.update(etapa=43,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
