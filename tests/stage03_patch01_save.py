#!/usr/bin/env python3
"""PATCH01: same tracked implementation, legacy and wrapper probes; independent integers."""
import hashlib, json, pathlib, subprocess, sys
from stage02_reconstructed_save_four import run
ROOT = pathlib.Path(__file__).resolve().parents[1]
PARENT = "614bc0edeee267c6acfe24aada8768093d912c5c"
PATH = "src/calendar_production.wat"
OLD = """  (func $save_big (param $dst i32) (param $raw i32)
    (call $divmod (global.get $TMP5) (global.get $TMP6) (local.get $raw) (global.get $M))
    (if (i32.eqz (call $len (global.get $TMP6))) (then (call $copy (local.get $dst) (global.get $M))) (else (call $copy (local.get $dst) (global.get $TMP6)))))"""
PATCH = """  ;; PATCH01: conservar el resto histórico erróneo como función invocable.
  (func $oldRemainder (param $dst i32) (param $raw i32)
    (call $divmod (global.get $TMP5) (global.get $TMP6) (local.get $raw) (global.get $M))
    (call $copy (local.get $dst) (global.get $TMP6)))

  ;; SAVE: reutiliza oldRemainder y representa el residuo cero mediante M.
  (func $save_big (param $dst i32) (param $raw i32)
    (call $oldRemainder (global.get $TMP6) (local.get $raw))
    (if (i32.eqz (call $len (global.get $TMP6))) (then (call $copy (local.get $dst) (global.get $M))) (else (call $copy (local.get $dst) (global.get $TMP6)))))"""
M = (1 << 127) - 1
MASK = (1 << 30) - 1

def sha(b): return hashlib.sha256(b).hexdigest()
def limbs(n):
    result = []
    while n:
        result.append(n & MASK)
        n >>= 30
    return result

def probe(name, raw, expected, callee):
    prep = [f"  (func ${name}_prepare", "    (call $init_m)"]
    for i, value in enumerate([len(limbs(raw))] + limbs(raw)):
        prep.append(f"    (i32.store offset={4*i} (global.get $TMP1) (i32.const {value}))")
    prep.append(f"    (call ${callee} (global.get $TMP0) (global.get $TMP1)))")
    checks = [f"(i32.eq (i32.load offset={4*i} (global.get $TMP0)) (i32.const {value}))"
              for i, value in enumerate([len(limbs(expected))] + limbs(expected))]
    pred = checks[0]
    for check in checks[1:]: pred = f"(i32.and {pred} {check})"
    prep += [f'  (func (export "{name}_predicate") (result i32)',
             f"    (call ${name}_prepare) {pred})",
             f'  (func (export "{name}_length") (result i32)',
             f"    (call ${name}_prepare) (call $len (global.get $TMP0)))"]
    return "\n".join(prep)

def main(out):
    out.mkdir(parents=True, exist_ok=False)
    before = subprocess.check_output(["git", "show", PARENT+":"+PATH], cwd=ROOT)
    raw = (ROOT/PATH).read_bytes()
    text = raw.decode("utf-8")
    assert hashlib.sha1(("blob %d\0" % len(before)).encode()+before).hexdigest() == "6139ce8dab95ed36dc403541b114785d47904d1d"
    assert before.decode().count(OLD) == 1 and text.count(PATCH) == 1
    # DISCOVERY02: reverse only the exact independently anchored new day-tag delta.
    # Historical PATCH01 reverse proof and all same-DUT Native probes remain intact.
    proof_text = text
    stage07_reverted = "(func $patchedDistance " in proof_text
    if stage07_reverted:
        from stage07_patch03_distance import reverse_patch03
        proof_text = reverse_patch03(proof_text)
    if "(func $oldDistance " in proof_text:
        from stage06_discovery03_distance import reverse_discovery03
        proof_text = reverse_discovery03(proof_text)
    if ";; PATCH02: reutilizar oldDayTag sin modificarlo." in proof_text:
        from stage05_patch02_day_tag import OLD_WRAPPER, PATCH_WRAPPER, PIN as PATCH02_PARENT_PIN
        from stage04_discovery02_day_tag import blob
        assert proof_text.count(PATCH_WRAPPER)==1
        proof_text = proof_text.replace(PATCH_WRAPPER, OLD_WRAPPER, 1)
        assert blob(proof_text.encode()) == PATCH02_PARENT_PIN
    if "(func $oldDayTag " in proof_text:
        from stage04_discovery02_day_tag import OLD_DAY, NEW_DAY, PIN, blob
        assert proof_text.count(NEW_DAY) == 1
        proof_text = proof_text.replace(NEW_DAY, OLD_DAY, 1)
        assert blob(proof_text.encode()) == PIN
    assert proof_text.replace(PATCH, OLD, 1).encode() == before
    assert text.count("(func $oldRemainder ") == 1 and text.count("(call $oldRemainder ") == 1
    cases = {"m":M,"2m":2*M,"3m":3*M,"m_plus_1":M+1,"one":1,"m_minus_1":M-1,"2m_plus_1":2*M+1}
    probes, expected = [], {}
    for name, x in cases.items():
        norm = 1 + ((x-1) % M)
        for kind, callee in (("legacy","oldRemainder"),("save","save_big")):
            key = kind+"_"+name
            probes.append(probe(key, x, norm, callee))
            exact = x % M if kind == "legacy" else norm
            expected[key] = {"predicate": int(exact == norm), "length":len(limbs(exact)), "raw":str(x), "normative":str(norm)}
    extra = "\n"+"\n".join(probes)+"\n"
    trimmed = text.rstrip()
    assert trimmed.endswith(")")
    overlay = trimmed[:-1]+extra+")"+text[len(trimmed):]
    assert overlay.replace(extra+")",")",1)==text
    (out/"parent.wat").write_bytes(before)
    (out/"source.wat").write_bytes(raw)
    wat=out/"probe.wat"; wasm=out/"probe.wasm"
    wat.write_text(overlay, encoding="utf-8")
    (out/"expected.json").write_text(json.dumps(expected,indent=2)+"\n")
    run(["wat2wasm",str(wat),"-o",str(wasm)],out,"compile")
    run(["wasm-validate",str(wasm)],out,"validate")
    observed = {}
    for key, exp in expected.items():
        observed[key] = {}
        for field in ("predicate","length"):
            observed[key][field] = run(["wasmkit","run",str(wasm),key+"_"+field],out,key+"-"+field,exp[field])
    assert all(not p.read_bytes() for p in out.glob("*.stderr"))
    assert (ROOT/PATH).read_bytes()==raw
    summary = dict(stage03_accepted=False, classification="PATCH01_FOCUSED_NATIVE", reverse_diff_exact=True, overlay_removal_exact=True, stage07_reverted_for_historical_save_regression=stage07_reverted, parent_sha256=sha(before), source_sha256=sha(raw), wasm_sha256=sha(wasm.read_bytes()), observed=observed, legacy_red=3, legacy_control_green=4, wrapper_green=7)
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print("PATCH01_FOCUSED_NATIVE_PASS",flush=True)
if __name__=="__main__":
    if len(sys.argv)!=2 or not __debug__: raise SystemExit("usage: script OUTPUT_DIR")
    main(pathlib.Path(sys.argv[1]).resolve())
