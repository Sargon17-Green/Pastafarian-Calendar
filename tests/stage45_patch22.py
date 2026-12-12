#!/usr/bin/env python3
"""PATCH22. Comparar cada índice antes de devolver una fila del generador antiguo."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage44_discovery22 as d
from stage44_discovery22 import p,q

BASE="93b027c212df5cef38612fc9f0b46b9a6af02379"
PIN="9c87847e3286254ec0fcfba1482f5f69d0dcb573"
PINS={**d.PINS,
      "tests/stage44_discovery22.py":"68eeba826565d1e812ac617f7673ad38e57fa134",
      "artifacts/stage44-discovery22-acceptance-20261212.md":"0b397aa54f6854bda2a53da8320d0fd0e61518c4",
      "artifacts/stage44-discovery22-expected-20261212.json":"8bbb96bd143590b2985d4f68f1c74ab2ebd29686"}
PATCH="""  ;; PATCH22. Una fila sin duplicados también puede tener un orden falso.
  ;; Comparar todos los índices antes de permitir la copia de la fila antigua.
  (global $legacyNameBuffer i32 (i32.const 46110000))
  (func $namesAfterComparison (param $n i32) (param $k i32) (param $rank i32) (param $out i32) (result i32)
    (local $i i32) (local $same i32) (local $offset i32)
    (if (i32.or (i32.gt_u (local.get $n) (i32.const 47)) (i32.gt_u (local.get $k) (local.get $n))) (then unreachable))
    (call $legacyNameRowWithRepeats (local.get $n) (local.get $k) (local.get $rank) (global.get $legacyNameBuffer))
    (call $s_fi_unrank_names (local.get $n) (local.get $k) (local.get $rank) (local.get $out))
    (local.set $same (i32.const 1))
    (block $checked (loop $check
      (br_if $checked (i32.ge_u (local.get $i) (local.get $k)))
      (local.set $offset (i32.shl (local.get $i) (i32.const 2)))
      (if (i32.ne (i32.load (i32.add (global.get $legacyNameBuffer) (local.get $offset)))
                  (i32.load (i32.add (local.get $out) (local.get $offset))))
        (then (local.set $same (i32.const 0))))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $check)))
    (if (local.get $same)
      (then
        (memory.copy (local.get $out) (global.get $legacyNameBuffer) (i32.shl (local.get $k) (i32.const 2)))))
    (local.get $same))

"""


def delta(old):
    assert q.blob(old)==d.PIN
    source=old.decode()
    anchor="  (func $s_fi_unrank_names "
    assert source.count(anchor)==1 and "46110000" not in source
    helpers=d.LEGACY+"\n"+PATCH
    text=source.replace(anchor,helpers+anchor)
    changes=[]
    for n,k,dst in [(17,"cutletCount","CUTLET"),(47,"monthCount","MONTH")]:
        call=f"(call $s_fi_unrank_names (i32.const {n}) (local.get ${k}) (global.get $s_FI_RANK) (global.get $s_FI_{dst}_NAMES))"
        assert text.count(call)==1
        new="(drop "+call.replace("$s_fi_unrank_names","$namesAfterComparison")+")"
        text=text.replace(call,new)
        changes.append((call,new))
    assert text.count("(call $namesAfterComparison ")==2
    assert text.count("(call $s_fi_unrank_names ")==1
    reverse=text.replace(helpers,"",1)
    for call,new in changes:reverse=reverse.replace(new,call)
    assert reverse==source
    return text.encode()


def regress(out,source,run):
    folder=out/"parche21"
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
    result.update(etapa=45,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
