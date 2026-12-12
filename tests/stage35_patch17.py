#!/usr/bin/env python3
"""PATCH17. Ordenar solo los grupos de igual longitud por su puerta de apertura."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage34_discovery17 as d
from stage34_discovery17 import p,q

BASE="894994cc6b651c7087b7fdc21b1fadf1e4b6dd4d"
PIN="2314eb776dcaeecfee063b91793e96489c623891"
PINS={**d.PINS,
      "tests/stage34_discovery17.py":"45101e2a764a80513345e6b96a4ef18e8caca057",
      "artifacts/stage34-discovery17-acceptance-20261212.md":"1ba04537b32c8a71b023709e066faa0974cbb0a2",
      "artifacts/stage34-discovery17-expected-20261212.json":"64d71af22f669b56fdfe84223cc13f5f8a2e9bf7"}
import stage33_ajuste as control
PATCH="""  ;; PATCH17. El orden estable anterior mantiene la llegada en cada empate.
  ;; Reordenar solo cada tramo empatado por la puerta inicial, ya cronológica.
  (func $yearOpening (param $word i32) (result i32)
    (i32.and (i32.shr_u (local.get $word) (i32.const 9)) (i32.const 511)))

  (func $patchOpeningRuns (param $base i32) (param $n i32)
    (local $a i32) (local $b i32) (local $i i32) (local $j i32)
    (local $len i32) (local $x i32) (local $prev i32)
    (block $done (loop $runs
      (br_if $done (i32.ge_u (local.get $a) (local.get $n)))
      (local.set $len (call $yearLengthAt (local.get $base) (local.get $a)))
      (local.set $b (i32.add (local.get $a) (i32.const 1)))
      (block $end (loop $scan
        (br_if $end (i32.ge_u (local.get $b) (local.get $n)))
        (br_if $end (i32.ne (call $yearLengthAt (local.get $base) (local.get $b)) (local.get $len)))
        (local.set $b (i32.add (local.get $b) (i32.const 1))) (br $scan)))
      (local.set $i (i32.add (local.get $a) (i32.const 1)))
      (block $sorted (loop $insert
        (br_if $sorted (i32.ge_u (local.get $i) (local.get $b)))
        (local.set $j (local.get $i))
        (local.set $x (i32.load (call $yearEntry (local.get $base) (local.get $j))))
        (block $found (loop $move
          (br_if $found (i32.eq (local.get $j) (local.get $a)))
          (local.set $prev (i32.load (call $yearEntry (local.get $base) (i32.sub (local.get $j) (i32.const 1)))))
          (br_if $found (i32.le_u (call $yearOpening (local.get $prev)) (call $yearOpening (local.get $x))))
          (i32.store (call $yearEntry (local.get $base) (local.get $j)) (local.get $prev))
          (local.set $j (i32.sub (local.get $j) (i32.const 1))) (br $move)))
        (i32.store (call $yearEntry (local.get $base) (local.get $j)) (local.get $x))
        (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $insert)))
      (local.set $a (local.get $b)) (br $runs))))

"""


def delta(old):
    assert q.blob(old)==d.PIN==control.PIN
    source=old.decode()
    start=source.index("  (func $year5000_wide ")
    end=source.index("  (func $find_target_year_wide ",start)
    body=source[start:end]
    code=body.replace("(local $counts i32)","(local $entries i32) (local $aux i32) (local $cap i32)")
    code=code.replace("(local $inside i32) (local $countAtLength i32)","(local $mark i32) (local $chosen i32)")
    code=code.replace(" (local $foundFlag i32)","")
    a=code.index("    (local.set $counts ")
    b=code.index("    (local.set $nGates ",a)
    c=code.index("    ;; Se cuenta",b)
    e=code.index("    (local.set $total ",c)
    code=code[:a]+code[b:c]+"""    ;; Tabla de 320 puertas como máximo. Dos vectores de 4 bytes por par.
    (if (i32.or (i32.lt_u (local.get $nGates) (i32.const 7)) (i32.gt_u (local.get $nGates) (i32.const 320))) (then unreachable))
    (local.set $mark (global.get $W_HEAP))
    (local.set $cap (i32.shr_u (i32.mul (local.get $nGates) (i32.sub (local.get $nGates) (i32.const 1))) (i32.const 1)))
    (local.set $entries (call $w_alloc (i32.shl (local.get $cap) (i32.const 2))))
"""+code[e:]
    a=code.index("            (i32.store\n")
    b=code.index("            (local.set $total ",a)
    code=code[:a]+"""            (if (i32.ge_u (local.get $bucket) (i32.const 5527)) (then unreachable))
            (if (i32.ge_u (local.get $total) (local.get $cap)) (then unreachable))
            (i32.store (call $yearEntry (local.get $entries) (local.get $total))
              (i32.or (i32.shl (local.get $L) (i32.const 18))
                (i32.or (i32.shl (local.get $i) (i32.const 9)) (local.get $j))))
"""+code[b:]
    a=code.index("    (call $sauce_wide ")
    b=code.index("    ;; Los grupos ",a)
    c=code.index("    (local.set $number ",b)
    code=code[:a]+"""    (local.set $aux (call $w_alloc (i32.shl (local.get $total) (i32.const 2))))
    (local.set $entries (call $oldStableLengthSort (local.get $entries) (local.get $aux) (local.get $total)))
    (call $patchOpeningRuns (local.get $entries) (local.get $total))
"""+code[a:b]+"""    (if (i32.or (i32.eqz (local.get $rank)) (i32.gt_u (local.get $rank) (local.get $total))) (then unreachable))
    (local.set $chosen (i32.load (call $yearEntry (local.get $entries) (i32.sub (local.get $rank) (i32.const 1)))))
    (local.set $chosenI (call $yearOpening (local.get $chosen)))
    (local.set $chosenJ (i32.and (local.get $chosen) (i32.const 511)))
    (global.set $W_HEAP (local.get $mark))
"""+code[c:]
    assert code.index("$rejectYearAfterLegacy")<code.index("$oldStableLengthSort")<code.index("$patchOpeningRuns")<code.index("$sauce_wide")<code.index("$choose_small_n")
    assert "$counts" not in code and "$foundFlag" not in code
    replacement=d.LEGACY+"\n"+PATCH+code
    result=source[:start]+replacement+source[end:]
    assert result.count(replacement)==1 and result.replace(replacement,body)==source
    return result.encode()


def regress(out,source,run):
    folder=out/"parche16"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    p.d.exercise(folder,source,False,run)
    run.__globals__["OUT"]=out
    control.regress(out,source,run)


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
    result.update(etapa=35,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
