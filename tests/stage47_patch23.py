#!/usr/bin/env python3
"""PATCH23. Lista virtual de meses con recuento exacto y acceso por rango."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stage46_discovery23 as d
from stage46_discovery23 import p,q

BASE="6c9035424f50e17edbd64ab1f5b8c7722ce007a3"
PIN="83bbf2d431b9b5a915ac2570a0862a114741e167"
PINS={**d.PINS,
      "tests/stage46_discovery23.py":"97a828f0c4e1dad7ace07d03a4f32b67d48a10a5",
      "artifacts/stage46-discovery23-acceptance-20261212.md":"131de07f0494d1111f197885f538b9fca204d8f6",
      "artifacts/stage46-discovery23-expected-20261212.json":"9a91c15455cb6e351cf7ad676a84e4cd07139b02"}
PATCH="""  ;; PATCH23. Guardar solo recuentos de sufijos. Si el total reducido supera
  ;; la mitad, contar los déficits respecto de 123 sin invertir la enumeración.
  ;; 48 por 2797 celdas de 48 bytes. 120^47 < 2^330, bastan 11 miembros.
  (global $vlBase i32 (i32.const 50100000))
  (global $vlLength (mut i32) (i32.const 0))
  (global $vlMonths (mut i32) (i32.const 0))
  (global $vlWidth (mut i32) (i32.const 0))
  (global $vlReverse (mut i32) (i32.const 0))

  (func $vlCell (param $d i32) (param $s i32) (result i32)
    (i32.add (global.get $vlBase)
      (i32.mul (i32.add (i32.mul (local.get $d) (i32.const 2797)) (local.get $s)) (i32.const 48))))

  (func $vlRelease
    (global.set $vlLength (i32.const 0))
    (global.set $vlMonths (i32.const 0))
    (memory.fill (global.get $vlBase) (i32.const 0) (i32.const 6444288)))

  (func $vlRead (param $d i32) (param $s i32) (param $dst i32)
    (if (i32.or (i32.gt_u (local.get $d) (i32.const 47)) (i32.gt_u (local.get $s) (global.get $vlWidth))) (then unreachable))
    (call $s_copy (local.get $dst) (call $vlCell (local.get $d) (local.get $s)))
    (call $s_normalize (local.get $dst)))

  (func $VirtualLegacyListCount (param $l i32) (param $k i32) (param $dst i32)
    (local $u i32) (local $v i32) (local $d i32) (local $s i32)
    (local $p i32) (local $prev i32) (local $minus i32) (local $j i32) (local $carry i64)
    (if (i32.or (i32.lt_u (local.get $l) (i32.const 252)) (i32.gt_u (local.get $l) (i32.const 5778))) (then unreachable))
    (if (i32.or (i32.lt_u (local.get $k) (i32.const 3)) (i32.gt_u (local.get $k) (i32.const 47))) (then unreachable))
    (local.set $u (i32.sub (local.get $l) (i32.mul (local.get $k) (i32.const 4))))
    (local.set $v (i32.sub (i32.mul (local.get $k) (i32.const 123)) (local.get $l)))
    (if (i32.or (i32.lt_s (local.get $u) (i32.const 0)) (i32.lt_s (local.get $v) (i32.const 0))) (then unreachable))
    (call $vlRelease)
    (global.set $vlReverse (i32.lt_u (local.get $v) (local.get $u)))
    (global.set $vlWidth (select (local.get $v) (local.get $u) (global.get $vlReverse)))
    (if (i32.gt_u (global.get $vlWidth) (i32.const 2796)) (then unreachable))
    (local.set $d (i32.const 0))
    (loop $ones
      (local.set $p (call $vlCell (local.get $d) (i32.const 0)))
      (i32.store (local.get $p) (i32.const 11))
      (i32.store offset=4 (local.get $p) (i32.const 1))
      (local.set $d (i32.add (local.get $d) (i32.const 1)))
      (br_if $ones (i32.le_u (local.get $d) (local.get $k))))
    ;; T[d,s] = T[d,s−1] + T[d−1,s] − T[d−1,s−120].
    (local.set $d (i32.const 1))
    (loop $rows
      (local.set $s (i32.const 1))
      (block $done (loop $columns
        (br_if $done (i32.gt_u (local.get $s) (global.get $vlWidth)))
        (br_if $done (i32.gt_u (local.get $s) (i32.mul (local.get $d) (i32.const 119))))
        (local.set $p (call $vlCell (local.get $d) (local.get $s)))
        (local.set $prev (i32.sub (local.get $p) (i32.const 134256)))
        ;; La celda [0,1] vale cero y sirve para columnas negativas.
        (local.set $minus (select (i32.sub (local.get $prev) (i32.const 5760))
          (i32.add (global.get $vlBase) (i32.const 48)) (i32.ge_u (local.get $s) (i32.const 120))))
        (i32.store (local.get $p) (i32.const 11))
        (local.set $carry (i64.const 0))
        (local.set $j (i32.const 4))
        (loop $limbs
          (local.set $carry (i64.add (local.get $carry)
            (i64.add (i64.load32_u (i32.sub (i32.add (local.get $p) (local.get $j)) (i32.const 48)))
              (i64.sub (i64.load32_u (i32.add (local.get $prev) (local.get $j)))
                       (i64.load32_u (i32.add (local.get $minus) (local.get $j)))))))
          (i64.store32 (i32.add (local.get $p) (local.get $j)) (i64.and (local.get $carry) (i64.const 1073741823)))
          (local.set $carry (i64.shr_s (local.get $carry) (i64.const 30)))
          (local.set $j (i32.add (local.get $j) (i32.const 4)))
          (br_if $limbs (i32.lt_u (local.get $j) (i32.const 48))))
        (if (i64.ne (local.get $carry) (i64.const 0)) (then unreachable))
        (local.set $s (i32.add (local.get $s) (i32.const 1))) (br $columns)))
      (local.set $d (i32.add (local.get $d) (i32.const 1)))
      (br_if $rows (i32.le_u (local.get $d) (local.get $k))))
    (call $vlRead (local.get $k) (global.get $vlWidth) (local.get $dst))
    (global.set $vlMonths (local.get $k))
    (global.set $vlLength (local.get $l)))

  (func $VirtualLegacyListItemAt1 (param $l i32) (param $k i32) (param $rank i32)
    (local $s i32) (local $left i32) (local $x i32) (local $cost i32) (local $rest i32)
    (if (i32.or (i32.eqz (global.get $vlLength)) (i32.ne (local.get $l) (global.get $vlLength))) (then unreachable))
    (if (i32.ne (local.get $k) (global.get $vlMonths)) (then unreachable))
    (local.set $s (global.get $vlWidth))
    (call $vlRead (local.get $k) (local.get $s) (global.get $s_BC_COUNT))
    (if (i32.or (i32.eqz (call $s_len (local.get $rank)))
      (i32.gt_s (call $s_cmp (local.get $rank) (global.get $s_BC_COUNT)) (i32.const 0))) (then unreachable))
    (local.set $left (local.get $k))
    (loop $position
      (local.set $left (i32.sub (local.get $left) (i32.const 1)))
      (local.set $x (i32.const 4))
      (block $chosen (loop $search
        (if (i32.gt_u (local.get $x) (i32.const 123)) (then unreachable))
        (local.set $cost (select (i32.sub (i32.const 123) (local.get $x))
          (i32.sub (local.get $x) (i32.const 4)) (global.get $vlReverse)))
        (local.set $rest (i32.sub (local.get $s) (local.get $cost)))
        (if (i32.le_u (local.get $rest) (i32.mul (local.get $left) (i32.const 119)))
          (then
            (call $vlRead (local.get $left) (local.get $rest) (global.get $s_BC_COUNT))
            (br_if $chosen (i32.le_s (call $s_cmp (local.get $rank) (global.get $s_BC_COUNT)) (i32.const 0)))
            (call $s_sub (local.get $rank) (local.get $rank) (global.get $s_BC_COUNT))))
        (local.set $x (i32.add (local.get $x) (i32.const 1))) (br $search)))
      (i32.store (i32.add (global.get $s_LENGTHS) (i32.shl
        (i32.sub (i32.sub (local.get $k) (local.get $left)) (i32.const 1)) (i32.const 2))) (local.get $x))
      (local.set $s (local.get $rest))
      (br_if $position (local.get $left)))
    (if (i32.or (local.get $s) (i32.ne (call $s_rank_small (local.get $rank)) (i32.const 1))) (then unreachable)))

"""


def delta(old):
    assert q.blob(old)==d.PIN
    source=old.decode()
    marker="  (func $s_count_bounded "
    helpers=d.LEGACY+"\n"+PATCH
    assert source.count(marker)==1
    text=source.replace(marker,helpers+marker)
    changes=[]
    for callee,wrapper,dst in [("$s_count_bounded","$VirtualLegacyListCount","$s_N"),
                                ("$s_unrank_bounded","$VirtualLegacyListItemAt1","$s_BC_RANK")]:
        args="(local.get $L) (local.get $monthCount)"
        old_call=f"(call {callee} {args} (i32.const 4) (i32.const 123) (global.get {dst}))"
        new_call=f"(call {wrapper} {args} (global.get {dst}))"
        if dst=="$s_BC_RANK":
            new_call+="\n    ;; Descartar la tabla antes de reutilizar la zona temporal para el tejido.\n    (call $vlRelease)"
        assert text.count(old_call)==1
        text=text.replace(old_call,new_call)
        changes.append((old_call,new_call))
    builder=text.split("  (func $build_year_structure_wide",1)[1].split("  (func $oldCacheGet",1)[0]
    assert builder.index("$VirtualLegacyListCount")<builder.index("(i32.const 31)")<builder.index("$VirtualLegacyListItemAt1")<builder.index("$vlRelease")<builder.index("$s_wp_build")
    assert 120**47<2**330 and 48*2797*48==6444288 and 50100000+6444288<65536*1024
    reverse=text.replace(helpers,"",1)
    for a,b in changes:reverse=reverse.replace(b,a)
    assert reverse==source
    return text.encode()


def bounds(out,source,run):
    folder=out/"tabla"
    folder.mkdir()
    run.__globals__["OUT"]=folder
    probe="""  (func (export "tabla") (result i32 i32 i32 i32 i32 i32 i32 i32 i32)
    (call $s_init_constants)
    (i32.store (i32.const 50099996) (i32.const 151))
    (i32.store (i32.const 56544288) (i32.const 251))
    (call $VirtualLegacyListCount (i32.const 2985) (i32.const 47) (global.get $s_N))
    (global.get $vlWidth)
    (global.get $vlReverse)
    (i32.load (i32.const 56544240))
    (call $vlRelease)
    (global.get $vlLength)
    (global.get $vlMonths)
    (i32.load (i32.const 50100000))
    (i32.load (i32.const 56544284))
    (i32.load (i32.const 50099996))
    (i32.load (i32.const 56544288)))"""
    (folder/"tabla.wat").write_text(q.overlay(source,[probe]),encoding="utf-8")
    wasm=str(folder/"tabla.wasm")
    run("compilar-tabla",["wat2wasm",str(folder/"tabla.wat"),"-o",wasm])
    run("validar-tabla",["wasm-validate",wasm])
    run("tabla",["wasmkit","run",wasm,"tabla"],[2796,1,11,0,0,0,0,151,251])
    run.__globals__["OUT"]=out


def regress(out,source,run):
    bounds(out,source,run)
    folder=out/"parche22"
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
    result.update(etapa=47,base=BASE)
    (out/"resumen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
