#!/usr/bin/env python3
"""PATCH14. Separar la vía amplia y reutilizar el módulo tras el rechazo."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage28_discovery14 as d
from stage28_discovery14 import p,q

BASE="0a298b43a80c7bdae82f65ec7a27a9e8c1754ef5"
PIN="12cce730aeb97c61f975d4bbf1c6b6db86cf1b91"
PINS={**d.PINS,
      "tests/stage28_discovery14.py":"e8b7886c8810d109cf49d25ab69381e6c0f98988",
      "artifacts/stage28-discovery14-acceptance-20261212.md":"b89e38db3a24472f73704199c7605b0a50ee85f3",
      "artifacts/stage28-discovery14-expected-20261212.json":"0992842a58581972b2dac2ffe7705ee9b6673293"}


def delta(old):
    assert q.blob(old)==d.PIN
    source=old.decode()
    short=source[source.index("  (func $s_choose_short "):source.index("  (func $s_choose_wide ")]
    start=source.index("  (func $s_choose_wide ")
    end=source.index("  (func $s_choose ",start)
    original=source[start:end]
    head=original.split("      (br $s_rej)))\n")[0]+"      (br $s_rej)))\n"
    assert head in original and head.count("(call $s_ring_step ")==head.count("(call $s_wide_ring_step ")==1
    assert head.index("(call $s_ring_step ")<head.index("(block $s_acc")<head.index("(call $s_wide_ring_step ")
    tail=original[len(head):]
    assert [line for line in tail.splitlines() if line.strip() and ";;" not in line]==p.d.LEGACY.replace(
        "(local.get $s_x)","(global.get $s_WIDE)").splitlines()[1:]
    call="    (call $biasedLegacyPick (global.get $s_WIDE) (local.get $s_n) (local.get $s_dst)))\n\n"
    comment="  ;; PATCH14. Solo N>M. El rechazo mueve el entero amplio sin leer más respuestas.\n"
    assert source.count("$s_choose_wide")==2 and "$wideDetour" not in source
    result=source.replace(original,comment+head+call).replace("$s_choose_wide","$wideDetour")
    assert short in result and result.count("(call $wideDetour ")==1
    assert result.count("(call $biasedLegacyPick ")==2
    assert result.replace("$wideDetour","$s_choose_wide").replace(comment+head+call,original)==source
    return result.encode()


def regress(out,source,run):
    folder=out/"parche13"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    wat,values=p.d.prepare(source,False)
    (folder/"sonda.wat").write_text(wat,encoding="utf-8")
    (folder/"esperado.json").write_bytes((q.ROOT/p.d.FIX).read_bytes())
    wasm=str(folder/"sonda.wasm")
    run("compilar",["wat2wasm",str(folder/"sonda.wat"),"-o",wasm])
    run("validar",["wasm-validate",wasm])
    for name,want in values.items():
        run(name,["wasmkit","run",wasm,name],want)
    before=subprocess.check_output(["git","show",p.BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    assert q.blob(before)==p.d.PIN
    p.witnesses(folder,before,source,run)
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
    result.update(etapa=29,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
