#!/usr/bin/env python3
"""PATCH24. Tejido diario contrastado, cierre lexicográfico y reservas separadas."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage48_discovery24 as d
from stage48_discovery24 import p,q

BASE="ee221344c9cad0fb25e67e68a0ddda68745302c2"
PIN="986fedf5b1bc17ee5634e193e6fe7eacd2d69515"
PINS={**d.PINS,
      "tests/stage48_discovery24.py":"02b02194ce3751e67404a079eff2e6b8f810f0b7",
      "artifacts/stage48-discovery24-acceptance-20261212.md":"ff8e3e8430a05d2b68582caaae590f2028e56e66",
      "artifacts/stage48-discovery24-expected-20261212.json":"435d112ecdd1d4ba6a4de24fdbb9a690baa6e260"}
PATCH="""  ;; PATCH24. Mantener el rango cronológico hasta la última posición.
  (func $weavingPatch (param $direction i32) (result i32)
    (local $pos i32) (local $same i32) (local $bytes i32)
    (call $legacyChooseEachDaySeparately (local.get $direction))
    (if (i32.ne (call $s_wf_unrank3 (global.get $s_RESULT)) (i32.const 1)) (then unreachable))
    (local.set $same (i32.const 1))
    (local.set $bytes (i32.shl (global.get $s_YEAR_LENGTH) (i32.const 2)))
    (block $done (loop $compare
      (br_if $done (i32.ge_u (local.get $pos) (local.get $bytes)))
      (if (i32.ne (i32.load (i32.add (global.get $ghostWeave) (local.get $pos)))
                  (i32.load (i32.add (global.get $s_WF_OUT) (local.get $pos))))
        (then (local.set $same (i32.const 0))))
      (local.set $pos (i32.add (local.get $pos) (i32.const 4)))
      (br $compare)))
    (if (local.get $same)
      (then (memory.copy (global.get $s_WF_OUT) (global.get $ghostWeave) (local.get $bytes))))
    (local.get $same))

  (func $weaveBySeal32
    (local $direction i32)
    (if (i32.eqz (call $s_len (global.get $s_N))) (then unreachable))
    (local.set $direction (call $ask (i32.const 4) (i32.const 32) (global.get $TMP4)))
    (call $s_copy (global.get $s_FIRST) (global.get $TMP4))
    (call $s_choose (global.get $s_FIRST) (local.get $direction) (global.get $s_N) (global.get $s_RESULT))
    (drop (call $weavingPatch (local.get $direction))))

"""


def delta(old):
    assert q.blob(old)==d.PIN
    source=old.decode()
    anchor="  (func $s_wf_unrank3 "
    changes=[(anchor,d.LEGACY+"\n"+PATCH+anchor),
      ("""        (if (i32.eq (local.get $s_a) (global.get $s_MONTH_COUNT))
          (then (return (call $s_ct_finish_closure (local.get $s_rank) (local.get $s_b) (local.get $s_R) (local.get $s_pos)))))""",
       """        ;; H[m,r]=1. Una vez abiertos todos los meses solo quedan los bloques
        ;; activos en orden de identificador. No reordenar por subconjuntos."""),
      ("""    (call $s_select_family (i32.const 4) (i32.const 32) (global.get $s_N) (global.get $s_RESULT))
    (drop (call $s_wf_unrank3 (global.get $s_RESULT)))""","    (call $weaveBySeal32)"),
      (";; Descartar la tabla antes de reutilizar la zona temporal para el tejido.",
       ";; Descartar la tabla antes de comenzar el tejido en reservas separadas.")]
    for symbol,a,b in [("s_WS_ROW_A",1000000,1400000),("s_WS_ROW_B",22500000,57000000),
                       ("s_WP_ARENA_START",50000000,83000000),("s_WP_ARENA",50000000,83000000),
                       ("s_GATE_OFFSETS",46003500,46003400)]:
        line,=[x for x in source.splitlines() if x.startswith("  (global $"+symbol+" ")]
        assert str(a) in line
        changes.append((line,line.replace(str(a),str(b))))
    text=source
    for a,b in changes:
        assert text.count(a)==1
        text=text.replace(a,b,1)
    assert "(call $s_ct_finish_closure " not in text
    for label in ["legacyChooseEachDaySeparately","weavingPatch","weaveBySeal32","s_wf_unrank3"]:
        assert text.count("(call $"+label+" ") + text.count("(call $"+label+")")==1
    assert 280000+4*(48+122*sum(range(48)))<1000000
    assert 1100000+47*4416<=1400000 and 1400000+5732*4416<46000000
    assert 46003000+4*17<=46003400 and 46003400+4*138<46004000
    assert 49300000+4*5778<49330000 and 49330000+4*47<50100000
    assert 56544288<57000000 and 57000000+5732*4416<83000000
    assert 83000000+(47+122*sum(range(47)))*4404+257*65536<768*1024**2
    reverse=text
    for a,b in reversed(changes):
        assert reverse.count(b)==1
        reverse=reverse.replace(b,a,1)
    assert reverse==source
    return text.encode()


def regress(out,source,run):
    folder=out/"parche23"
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
    result.update(etapa=49,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
