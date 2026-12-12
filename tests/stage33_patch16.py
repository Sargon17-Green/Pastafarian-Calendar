#!/usr/bin/env python3
"""PATCH16. Aplicar el máximo efectivo antes de contar candidatos."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage32_discovery16 as d
from stage32_discovery16 import p,q

BASE="0180815b7a92c3182886f367f6f48a567912548f"
PIN="26074c9112bf0f04d2fa3aaa0451734a6e62b5bb"
PINS={**d.PINS,
      "tests/stage32_discovery16.py":"4899368fb956092af282e885023a43d6bc5c71f5",
      "artifacts/stage32-discovery16-acceptance-20261212.md":"62d46b0edc8ce5044ea2c0ee75f166cffb14287d",
      "artifacts/stage32-discovery16-expected-20261212.json":"119452850c02f8d93f5b34a26fa1f37209c19570"}


def delta(old):
    assert q.blob(old)==d.PIN
    source=old.decode()
    anchor="  (func $next_year_wide "
    assert source.count(anchor)==1
    helpers="""  ;; PATCH16. La regla antigua admite tres longitudes de más. Se mantiene
  ;; intacta y el filtro posterior las rechaza antes de contar u ordenar.
"""+d.LEGACY+"""  (global $REAL_YEAR_MAX_PATCH i32 (i32.const 5778))
  (func $rejectYearAfterLegacy (param $length i32) (result i32)
    (if (call $legacyYearTooLong (local.get $length)) (then (return (i32.const 1))))
    (i32.gt_u (local.get $length) (global.get $REAL_YEAR_MAX_PATCH)))

"""
    text=source.replace(anchor,helpers+anchor)
    changes=[]
    for var,label,count in [("length","countDone",2),("L","countJDone",1)]:
        a=f"(br_if ${label} (i32.gt_u (local.get ${var}) (i32.const 5778)))"
        b=f"(br_if ${label} (call $rejectYearAfterLegacy (local.get ${var})))"
        assert text.count(a)==count
        text=text.replace(a,b)
        changes.append((a,b))
    assert text.count("(call $rejectYearAfterLegacy ")==3
    assert text.count("(i32.const 5781)")==1 and text.count("(global.get $LEGACY_YEAR_MAX)")==1
    reverse=text.replace(helpers,"",1)
    for a,b in changes:
        reverse=reverse.replace(b,a)
    assert source==reverse
    return text.encode()


def regress(out,source,run):
    folder=out/"parche15"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    p.d.exercise(folder,source,False,run)
    p.carry(folder,source,run)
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
    result.update(etapa=33,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
