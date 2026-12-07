#!/usr/bin/env python3
"""DISCOVERY03: exact tracked production counts, independent integer expectations."""
import json, pathlib, subprocess, sys
from stage02_reconstructed_save_four import run
from stage04_discovery02_day_tag import ROOT, PATH, F, blob, sha, counts, norm, predicate

PARENT = "aa199f148bfb127509627896b3ffe73ce54dd740"
PIN = "eec2dcfb608bf6ac8947e226fd9a47e279800d9e"
OLD_HEAD = "  (func $work_counts_wide (param $c i32) (param $t i32)\n    (local $f i32) (local $d i32) (local $cmpct i32)"
NEW_HEAD = "  ;; DISCOVERY03: distancia histórica entre las etiquetas ya corregidas.\n  ;; Los tags i64 caben en M; la resta de magnitudes conserva cero literal.\n  (func $oldDistance (param $ctag i32) (param $ttag i32) (param $dst i32)\n    (if (i32.ge_s (call $cmp (local.get $ctag) (local.get $ttag)) (i32.const 0))\n      (then (call $sub (local.get $dst) (local.get $ctag) (local.get $ttag)))\n      (else (call $sub (local.get $dst) (local.get $ttag) (local.get $ctag)))))\n\n  (func $work_counts_wide (param $c i32) (param $t i32)\n    (local $f i32) (local $cmpct i32)"
OLD_BODY = "    (local.set $d (call $w_abs_diff (local.get $t) (local.get $c)))\n    (call $w_mag_to_saved (local.get $d) (call $count (i32.const 3)))\n    (call $r_add_small (call $count (i32.const 3)) (call $count (i32.const 3)) (i32.const 1))"
NEW_BODY = "    (call $oldDistance (call $count (i32.const 1)) (call $count (i32.const 2)) (call $count (i32.const 3)))"

def reverse_discovery03(text):
    assert text.count(NEW_HEAD)==1 and text.count(NEW_BODY)==1
    reverted=text.replace(NEW_BODY,OLD_BODY,1).replace(NEW_HEAD,OLD_HEAD,1)
    assert blob(reverted.encode("utf-8"))==PIN
    return reverted

def main(out):
    out.mkdir(parents=True, exist_ok=False)
    parent=subprocess.check_output(["git","show",PARENT+":"+PATH],cwd=ROOT)
    raw=(ROOT/PATH).read_bytes()
    text=raw.decode("utf-8")
    assert blob(parent)==PIN and reverse_discovery03(text).encode("utf-8")==parent
    assert text.count("(func $oldDistance ")==1 and text.count("(call $oldDistance ")==1
    assert text.count("(call $day_count_wide ")==2 and text.count("(call $work_counts_wide ")==1
    cases=[("before_adj",F-2,F-1),("before_rev",F-1,F-2),("after_adj",F+1,F+2),
           ("equal",F,F),("before_gap",F-3,F-1),("after_gap",F+1,F+4),
           ("cross",F-1,F+1),("cross_rev",F+1,F-1),
           ("extreme",-(1<<63),(1<<63)-1),("min_before",-(1<<63),F-1)]
    probes=[]; expected={}
    for name,c,t in cases:
        normative=counts(c,t,norm)
        legacy=normative.copy()
        legacy[2]=abs(norm(c)-norm(t))
        expected[name]={"c":str(c),"t":str(t),"normative":list(map(str,normative)),
                        "legacy":list(map(str,legacy)),"same":int(normative==legacy)}
        probes.append(f"  (func ${name}_prepare (call $init_m) (call $work_counts_wide (call $w_from_i64 (i64.const {c})) (call $w_from_i64 (i64.const {t}))))")
        for kind,values in (("normative",normative),("legacy",legacy)):
            probes.append(f'  (func (export "{name}_{kind}") (result i32) (call ${name}_prepare) {predicate(values)})')
    extra="\n"+"\n".join(probes)+"\n"
    trimmed=text.rstrip(); assert trimmed.endswith(")")
    overlay=trimmed[:-1]+extra+")"+text[len(trimmed):]
    assert overlay.replace(extra+")",")",1)==text
    (out/"parent.wat").write_bytes(parent); (out/"source.wat").write_bytes(raw)
    (out/"expected.json").write_text(json.dumps(expected,indent=2)+"\n")
    wat=out/"probe.wat"; wasm=out/"probe.wasm"; wat.write_text(overlay,encoding="utf-8")
    run(["wat2wasm",str(wat),"-o",str(wasm)],out,"compile")
    run(["wasm-validate",str(wasm)],out,"validate")
    observed={}
    for name,row in expected.items():
        observed[name]={}
        for kind,want in (("normative",row["same"]),("legacy",1)):
            observed[name][kind]=run(["wasmkit","run",str(wasm),name+"_"+kind],out,name+"-"+kind,want)
    assert all(not p.read_bytes() for p in out.glob("*.stderr"))
    assert (ROOT/PATH).read_bytes()==raw
    red=sum(v["normative"]==0 for v in observed.values())
    assert red==7 and sum(v["normative"]==1 for v in observed.values())==3
    assert all(v["legacy"]==1 for v in observed.values())
    (out/"summary.json").write_text(json.dumps(dict(classification="DISCOVERY03_EXPECTED_RED",
        stage06_accepted=False,reverse_diff_exact=True,overlay_removal_exact=True,source_blob=blob(raw),
        source_sha256=sha(raw),wasm_sha256=sha(wasm.read_bytes()),expected_red=7,control_green=3,
        legacy_exact=10,other_four_counts_exact=10,observed=observed),indent=2)+"\n")
    print("DISCOVERY03_NATIVE_EXPECTED_RED_GATE_PASS",flush=True)

if __name__=="__main__":
    if len(sys.argv)!=2 or not __debug__: raise SystemExit("usage: script OUTPUT_DIR")
    main(pathlib.Path(sys.argv[1]).resolve())
