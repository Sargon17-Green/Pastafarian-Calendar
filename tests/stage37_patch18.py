#!/usr/bin/env python3
"""PATCH18. Descartar la estimación antes del recorrido entre años."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage36_discovery18 as d
from stage36_discovery18 import p,q

BASE="3455f73ce77c0102cb2b11f61b76ce24493d1b0b"
PIN="2cd3ef2ff71149b8c5af5158c40d1c4ff9874c04"
PINS={**d.PINS,
      "tests/stage36_discovery18.py":"b1b7e3ef81197cbd48806732f574f7fdd767c459",
      "artifacts/stage36-discovery18-acceptance-20261212.md":"99f5e58f5584ac77683416f416e980633d36bcbe",
      "artifacts/stage36-discovery18-expected-20261212.json":"5b41926e97b77e067c116c1509c71087ad718c88"}


def delta(old):
    assert q.blob(old)==d.PIN
    source=old.decode()
    anchor="  (func $find_target_year_wide "
    start="    (local.set $y (call $year5000_wide (local.get $cDay)))\n"
    assert source.count(anchor)==source.count(start)==1 and "$oldJumpGuess" not in source
    helpers=d.LEGACY+"""
  ;; PATCH18. Los años no duran siempre 365 días. La estimación es solo
  ;; diagnóstica y sus temporales se liberan antes de caminar año a año.
  (func $ignoreJumpEstimate (param $anchor i32) (param $target i32)
    (local $mark i32)
    (local.set $mark (global.get $W_HEAP))
    (drop (call $oldJumpGuess (local.get $anchor) (local.get $target)))
    (global.set $W_HEAP (local.get $mark)))

"""
    call="    (call $ignoreJumpEstimate (local.get $y) (local.get $tDay))\n"
    result=source.replace(anchor,helpers+anchor).replace(start,start+call)
    assert start+call+"    (block $forwardDone" in result
    assert result.count("(call $oldJumpGuess ")==result.count("(call $ignoreJumpEstimate ")==1
    assert result.replace(call,"",1).replace(helpers,"",1)==source
    return result.encode()


def regress(out,source,run):
    folder=out/"parche17"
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
    result.update(etapa=37,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
