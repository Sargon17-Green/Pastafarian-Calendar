#!/usr/bin/env python3
"""PATCH02: paired historical RED and tracked production GREEN, exact five counts."""
import json, pathlib, subprocess, sys
from stage02_reconstructed_save_four import run
from stage04_discovery02_day_tag import ROOT, PATH, F, blob, sha, counts, norm, legacy, predicate

PARENT = "0bdd1d059e71a69ba9368ac9530f0cb9f7c0bc9f"
PIN = "875bab3f93288c16a77880f6de2f1b3ea6f54006"
OLD_WRAPPER = """  (func $day_count_wide (param $day i32) (param $foundation i32) (param $dst i32)
    (call $oldDayTag (local.get $day) (local.get $foundation) (local.get $dst)))"""
PATCH_WRAPPER = """  ;; PATCH02: reutilizar oldDayTag sin modificarlo.
  (func $day_count_wide (param $day i32) (param $foundation i32) (param $dst i32)
    (local $cmpv i32)
    (local.set $cmpv (call $w_cmp (local.get $day) (local.get $foundation)))
    (call $oldDayTag (local.get $day) (local.get $foundation) (local.get $dst))
    (if (i32.eqz (local.get $cmpv))
      (then (call $r_from_u64 (local.get $dst) (i64.const 1)) (return)))
    (if (i32.gt_s (local.get $cmpv) (i32.const 0))
      (then (call $r_add_small (local.get $dst) (local.get $dst) (i32.const 1)))))"""

def main(out):
    out.mkdir(parents=True, exist_ok=False)
    parent = subprocess.check_output(["git", "show", PARENT+":"+PATH], cwd=ROOT)
    tracked = (ROOT/PATH).read_bytes()
    raw = tracked
    text = raw.decode()
    reverted_stage07 = "(func $patchedDistance " in text
    if reverted_stage07:
        from stage07_patch03_distance import reverse_patch03
        text = reverse_patch03(text)
        raw = text.encode("utf-8")
        (out/"tracked-stage07.wat").write_bytes(tracked)
    reverted_stage06 = "(func $oldDistance " in text
    if reverted_stage06:
        (out/"tracked-stage06.wat").write_bytes(raw)
        from stage06_discovery03_distance import reverse_discovery03
        text = reverse_discovery03(text)
        raw = text.encode("utf-8")
    assert blob(parent)==PIN and parent.decode().count(OLD_WRAPPER)==1
    assert text.count(PATCH_WRAPPER)==1 and text.replace(PATCH_WRAPPER,OLD_WRAPPER,1).encode()==parent
    assert text.count("(call $oldDayTag ")==1 and text.count("(call $day_count_wide ")==2
    assert text.count("(call $work_counts_wide ")==1
    cases=[("before2",F-2,F-1),("before_reverse",F-1,F-2),
           ("foundation",F,F),("forward",F+1,F+2),("cross",F-1,F+1),
           ("min_max",-(1<<63),(1<<63)-1),("min_control",-(1<<63),F-1)]
    probes=[]; expected={}
    for name,c,t in cases:
        n=counts(c,t,norm); o=counts(c,t,legacy)
        expected[name]={"c":str(c),"t":str(t),"normative":list(map(str,n)),
                        "legacy":list(map(str,o)),"same":int(n==o)}
        probes.append(f"  (func ${name}_prepare (call $init_m) (call $work_counts_wide (call $w_from_i64 (i64.const {c})) (call $w_from_i64 (i64.const {t}))))")
        for kind,values in (("normative",n),("legacy",o)):
            probes.append(f'  (func (export "{name}_{kind}") (result i32) (call ${name}_prepare) {predicate(values)})')
    extra="\n"+"\n".join(probes)+"\n"
    (out/"expected.json").write_text(json.dumps(expected,indent=2)+"\n")
    (out/"parent.wat").write_bytes(parent); (out/"source.wat").write_bytes(raw)
    observed={}; hashes={}
    for variant,base in (("legacy",parent.decode()),("wrapper",text)):
        trimmed=base.rstrip(); assert trimmed.endswith(")")
        overlay=trimmed[:-1]+extra+")"+base[len(trimmed):]
        assert overlay.replace(extra+")",")",1)==base
        wat=out/(variant+"-probe.wat"); wasm=out/(variant+"-probe.wasm")
        wat.write_text(overlay)
        run(["wat2wasm",str(wat),"-o",str(wasm)],out,variant+"-compile")
        run(["wasm-validate",str(wasm)],out,variant+"-validate")
        hashes[variant]=sha(wasm.read_bytes())
        observed[variant]={}
        for name,row in expected.items():
            observed[variant][name]={}
            for kind in ("normative","legacy"):
                want=1 if variant==("wrapper" if kind=="normative" else "legacy") else row["same"]
                observed[variant][name][kind]=run(["wasmkit","run",str(wasm),name+"_"+kind],out,variant+"-"+name+"-"+kind,want)
    assert all(not p.read_bytes() for p in out.glob("*.stderr"))
    assert (ROOT/PATH).read_bytes()==tracked
    assert sum(v["normative"]==0 for v in observed["legacy"].values())==4
    assert all(v["normative"]==1 for v in observed["wrapper"].values())
    (out/"summary.json").write_text(json.dumps(dict(classification="PATCH02_PAIRED_NATIVE",stage05_accepted=False,
        reverse_diff_exact=True,overlay_removal_exact=True,source_blob=blob(raw),parent_blob=blob(parent),
        stage07_reverted_for_historical_five_count_regression=reverted_stage07, stage06_reverted_for_historical_five_count_regression=reverted_stage06,tracked_blob=blob(tracked),
        source_sha256=sha(raw),wasm_sha256=hashes,legacy_red=4,legacy_control_green=3,wrapper_green=7,
        observed=observed),indent=2)+"\n")
    print("PATCH02_PAIRED_NATIVE_GATE_PASS",flush=True)

if __name__=="__main__":
    if len(sys.argv)!=2 or not __debug__: raise SystemExit("usage: script OUTPUT_DIR")
    main(pathlib.Path(sys.argv[1]).resolve())
