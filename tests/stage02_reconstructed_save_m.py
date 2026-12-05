#!/usr/bin/env python3
"""Reconstruct the known SAVE(M) defect in a temporary copy; no historical-original claim."""
import hashlib, json, pathlib, re, resource, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "src/calendar_production.wat"
PIN = "6139ce8dab95ed36dc403541b114785d47904d1d"
OLD = "    (if (i32.eqz (call $len (global.get $TMP6))) (then (call $copy (local.get $dst) (global.get $M))) (else (call $copy (local.get $dst) (global.get $TMP6)))))"
NEW = "    (call $copy (local.get $dst) (global.get $TMP6)))"
M = (1 << 127) - 1
def sha(x): return hashlib.sha256(x).hexdigest()
def run(args, out, label, expected=None):
    def cap():
        resource.setrlimit(resource.RLIMIT_AS, (1024**3, 1024**3))
    try:
        p = subprocess.run(args, capture_output=True, timeout=30, preexec_fn=cap)
        rc, stdout, stderr = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        rc, stdout, stderr = 124, e.stdout or b"", e.stderr or b""
    (out / (label + ".stdout")).write_bytes(stdout)
    (out / (label + ".stderr")).write_bytes(stderr)
    value = None
    if expected is not None:
        match = re.fullmatch(rb"\[(?:I32|i32|WasmTypes\.Value\.i32)\((-?\d+)\)\]", stdout.strip())
        value = int(match.group(1)) if match else None
    row = dict(label=label, rc=rc, expected=expected, actual=value, passed=rc == 0 and (expected is None or (value == expected and not stderr)))
    with (out / "cases.jsonl").open("a") as f: f.write(json.dumps(row)+"\n")
    print(json.dumps(row), flush=True)
    if not row["passed"]: raise SystemExit("RECONSTRUCTION_FAILED: "+label)
    return value

def main(out):
    out.mkdir(parents=True, exist_ok=False)
    raw = SRC.read_bytes()
    assert hashlib.sha1(("blob %d\0" % len(raw)).encode()+raw).hexdigest() == PIN
    text = raw.decode("utf-8")
    assert text.count(OLD) == 1 and NEW not in text and text.rstrip().endswith(")")
    mutated = text.replace(OLD, NEW, 1)
    assert mutated.count(NEW) == 1 and mutated.replace(NEW, OLD, 1) == text
    (out / "source.wat").write_bytes(raw)
    (out / "reconstructed-red.wat").write_text(mutated, encoding="utf-8")
    limbs = [(M >> (30*i)) & ((1<<30)-1) for i in range(5)]
    common = "(call $init_m) (call $save_big (global.get $TMP0) (global.get $M))"
    checks = ["(i32.eq (call $len (global.get $TMP0)) (i32.const 5))"] + [
      f"(i32.eq (call $limb (global.get $TMP0) (i32.const {i})) (i32.const {v}))" for i,v in enumerate(limbs)]
    expr = checks[0]
    for check in checks[1:]: expr = f"(i32.and {expr} {check})"
    extra = '\n  (func (export "qa_save_m_predicate") (result i32) '+common+' '+expr+')\n  (func (export "qa_save_m_length") (result i32) '+common+' (call $len (global.get $TMP0)))\n'
    for label, variant, pred, length in [("green",text,1,5),("red",mutated,0,0)]:
        trimmed = variant.rstrip()
        instrumented = trimmed[:-1]+extra+")"+variant[len(trimmed):]
        assert instrumented.replace(extra+")",")",1) == variant
        wat = out / (label+".wat"); wasm = out / (label+".wasm")
        wat.write_text(instrumented,encoding="utf-8")
        run(["wat2wasm",str(wat),"-o",str(wasm)],out,label+"-compile")
        run(["wasm-validate",str(wasm)],out,label+"-validate")
        run(["wasmkit","run",str(wasm),"qa_save_m_predicate"],out,label+"-predicate",pred)
        run(["wasmkit","run",str(wasm),"qa_save_m_length"],out,label+"-length",length)
    assert SRC.read_bytes() == raw
    summary = dict(classification="RECONSTRUCTED_NOT_ORIGINAL", source_blob=PIN, source_sha256=sha(raw), reconstructed_sha256=sha(mutated.encode()), reverse_diff_exact=True, mathematical_expected_M=str(M), limbs=limbs, green_predicate=1, red_predicate=0, green_length=5, red_length=0, stage02_accepted=False)
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print("SAVE_M_RECONSTRUCTED_RED_GREEN_PASS",flush=True)
if __name__=="__main__":
    if len(sys.argv)!=2 or not __debug__: raise SystemExit("usage: script OUTPUT_DIR")
    main(pathlib.Path(sys.argv[1]).resolve())
