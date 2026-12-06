#!/usr/bin/env python3
"""DISCOVERY02: actual work_counts_wide path; independent integer expectations."""
import hashlib, json, pathlib, subprocess, sys
from stage02_reconstructed_save_four import run
ROOT = pathlib.Path(__file__).resolve().parents[1]
PARENT = "11049e5e7d56e2d33ff7b5b6ebbe47615a1ec690"
PIN = "538cc6807d41b196914b496e0ca9350689efc2e5"
PATH = "src/calendar_production.wat"
OLD_DAY = "  (func $day_count_wide (param $day i32) (param $foundation i32) (param $dst i32)\n    (local $cmpv i32) (local $d i32)\n    (local.set $cmpv (call $w_cmp (local.get $day) (local.get $foundation)))\n    (if (i32.eqz (local.get $cmpv)) (then (call $r_from_u64 (local.get $dst) (i64.const 1)) (return)))\n    (local.set $d (call $w_abs_diff (local.get $day) (local.get $foundation)))\n    (call $w_mag_to_saved (local.get $d) (local.get $dst))\n    (call $r_mul_small (local.get $dst) (local.get $dst) (i32.const 2))\n    (if (i32.gt_s (local.get $cmpv) (i32.const 0)) (then (call $r_add_small (local.get $dst) (local.get $dst) (i32.const 1)))))"
NEW_DAY = "  ;; DISCOVERY02: etiqueta histórica errónea; aún no aplicar PATCH02.\n  ;; Para ABI i64 la magnitud duplicada cabe exactamente en el anillo M.\n  (func $oldDayTag (param $day i32) (param $foundation i32) (param $dst i32)\n    (local $d i32)\n    (local.set $d (call $w_abs_diff (local.get $day) (local.get $foundation)))\n    ;; Cero literal de la etiqueta, NO SAVE(0)=M.\n    (if (i32.eqz (call $w_len (local.get $d))) (then (call $zero (local.get $dst)) (return)))\n    (call $w_mag_to_saved (local.get $d) (local.get $dst))\n    (call $r_mul_small (local.get $dst) (local.get $dst) (i32.const 2)))\n\n  (func $day_count_wide (param $day i32) (param $foundation i32) (param $dst i32)\n    (call $oldDayTag (local.get $day) (local.get $foundation) (local.get $dst)))"
F = -15055671
M = (1 << 127) - 1
MASK = (1 << 30) - 1

def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(("blob %d\0" % len(b)).encode()+b).hexdigest()
def limbs(n):
    a = []
    while n:
        a.append(n & MASK)
        n >>= 30
    return a
def saved(x): return (x-1) % M + 1
def norm(d): return 2*abs(d-F) + int(d>=F)
def legacy(d): return 2*abs(d-F)
def counts(c,t,tag):
    return [tag(c), tag(t), abs(t-c)+1, saved(tag(c)+tag(t)), 1 if t<c else 2 if t==c else 3]
def predicate(values):
    checks=[]
    for slot,n in enumerate(values,1):
        for i,v in enumerate([len(limbs(n))]+limbs(n)):
            checks.append(f"(i32.eq (i32.load offset={4*i} (call $count (i32.const {slot}))) (i32.const {v}))")
    p=checks[0]
    for q in checks[1:]: p=f"(i32.and {p} {q})"
    return p
def main(out):
    out.mkdir(parents=True, exist_ok=False)
    parent=subprocess.check_output(["git","show",PARENT+":"+PATH],cwd=ROOT)
    raw=(ROOT/PATH).read_bytes(); text=raw.decode()
    assert blob(parent)==PIN and parent.decode().count(OLD_DAY)==1 and text.count(NEW_DAY)==1
    assert text.replace(NEW_DAY,OLD_DAY,1).encode()==parent
    assert text.count("(call $oldDayTag ")==1 and text.count("(call $day_count_wide ")==2
    assert text.count("(call $work_counts_wide ")==1
    cases=[("before2",F-2,F-1),("before_reverse",F-1,F-2),
           ("foundation",F,F),("forward",F+1,F+2),("cross",F-1,F+1),
           ("min_max",-(1<<63),(1<<63)-1),("min_control",-(1<<63),F-1)]
    probes=[]; expected={}
    for name,c,t in cases:
        n=counts(c,t,norm); old=counts(c,t,legacy)
        expected[name]={"c":str(c),"t":str(t),"normative":list(map(str,n)),"legacy":list(map(str,old)),
                        "normative_predicate":int(n==old),"legacy_predicate":1}
        probes.append(f"  (func ${name}_prepare (call $init_m) (call $work_counts_wide (call $w_from_i64 (i64.const {c})) (call $w_from_i64 (i64.const {t}))))")
        for kind,values in (("normative",n),("legacy",old)):
            probes.append(f'  (func (export "{name}_{kind}") (result i32) (call ${name}_prepare) {predicate(values)})')
    extra="\n"+"\n".join(probes)+"\n"
    trimmed=text.rstrip(); assert trimmed.endswith(")")
    overlay=trimmed[:-1]+extra+")"+text[len(trimmed):]
    assert overlay.replace(extra+")",")",1)==text
    (out/"parent.wat").write_bytes(parent); (out/"source.wat").write_bytes(raw)
    (out/"expected.json").write_text(json.dumps(expected,indent=2)+"\n")
    wat=out/"probe.wat"; wasm=out/"probe.wasm"; wat.write_text(overlay)
    run(["wat2wasm",str(wat),"-o",str(wasm)],out,"compile")
    run(["wasm-validate",str(wasm)],out,"validate")
    observed={}
    for name,row in expected.items():
        observed[name]={}
        for kind in ("normative","legacy"):
            observed[name][kind]=run(["wasmkit","run",str(wasm),name+"_"+kind],out,name+"-"+kind,row[kind+"_predicate"])
    assert all(not p.read_bytes() for p in out.glob("*.stderr"))
    assert (ROOT/PATH).read_bytes()==raw
    red=sum(v["normative"]==0 for v in observed.values()); green=len(observed)-red
    assert (red,green)==(4,3)
    (out/"summary.json").write_text(json.dumps(dict(classification="DISCOVERY02_EXPECTED_RED",stage04_accepted=False,reverse_diff_exact=True,overlay_removal_exact=True,source_blob=blob(raw),source_sha256=sha(raw),wasm_sha256=sha(wasm.read_bytes()),expected_red=red,control_green=green,legacy_exact=len(observed),observed=observed),indent=2)+"\n")
    print("DISCOVERY02_NATIVE_EXPECTED_RED_GATE_PASS",flush=True)
if __name__=="__main__":
    if len(sys.argv)!=2 or not __debug__: raise SystemExit("usage: script OUTPUT_DIR")
    main(pathlib.Path(sys.argv[1]).resolve())
