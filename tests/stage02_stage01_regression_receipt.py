#!/usr/bin/env python3
"""Audit 56 historical records and run only the missing raw resolver receipt.
Host checks literal historical results; no new calendar oracle and no SAVE rerun.
"""
import hashlib, json, pathlib, re, resource, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[1]
def blob(data):
    return hashlib.sha1(("blob %d\0" % len(data)).encode()+data).hexdigest()
def locked(path, pin):
    data = (ROOT / path).read_bytes()
    assert blob(data) == pin, (path, blob(data), pin)
    return data
def run(args, out, label):
    def cap():
        resource.setrlimit(resource.RLIMIT_AS, (1024**3, 1024**3))
    start = time.monotonic()
    try:
        p = subprocess.run(args, capture_output=True, timeout=30, preexec_fn=cap)
        rc, stdout, stderr = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        rc, stdout, stderr = 124, e.stdout or b"", e.stderr or b""
    (out / (label+".stdout")).write_bytes(stdout)
    (out / (label+".stderr")).write_bytes(stderr)
    result = dict(label=label, argv=args, exit=rc, elapsed_seconds=time.monotonic()-start)
    with (out/"commands.jsonl").open("a") as f:
        f.write(json.dumps(result)+"\n")
    print(json.dumps(result),flush=True)
    assert rc==0 and not stderr, label
    return stdout
def main(out):
    out.mkdir(parents=True, exist_ok=False)
    m = json.loads((ROOT/"artifacts/stage02-stage01-regression-matrix-20261206.json").read_text())
    assert m["project_id"]=="PC-BRANCH-WAT-SPANISH"
    rows=m["rows"]
    assert [r["id"] for r in rows]==list(range(1,57))
    aggregate=locked("artifacts/stage01-verification.log",m["aggregate_blob"]).decode()
    production=locked("src/calendar_production.wat",m["production_blob"])
    # The accepted four-case red modifies only this separate module. Do not rerun it.
    old=b"    (if (i32.eqz (call $len (global.get $TMP6))) (then (call $copy (local.get $dst) (global.get $M))) (else (call $copy (local.get $dst) (global.get $TMP6)))))"
    new=b"    (call $copy (local.get $dst) (global.get $TMP6)))"
    assert production.count(old)==1 and new not in production
    red=production.replace(old,new,1)
    assert red.count(new)==1 and red.replace(new,old,1)==production
    assert hashlib.sha256(red).hexdigest()=="6cc759c7cdcf54f2ed10d49c7a312147da49402fdbd53c786e9caeb8e425d9ec"
    sources={}
    counts={}
    parsed=[]
    for r in rows:
        src=r["source"]
        raw=locked(src,r["current_blob"])
        assert not re.search(rb"\(\s*import\s",raw), ("external import",src)
        assert ('(export "'+r["export"]+'"').encode() in raw
        sources[src]=r["current_blob"]
        record=locked(r["record"],r["record_blob"]).decode().strip()
        expected="$ wasmkit run "+src+" "+r["export"]+"\n"+r["expected"]+"\nTIEMPO_REAL="+r["historical_seconds"]
        assert record==expected and expected in aggregate, r["id"]
        k=r["disposition"]; counts[k]=counts.get(k,0)+1
        if k=="RETAINED_IDENTICAL_STAGE01": assert r["baseline_blob"]==r["current_blob"]
        elif k=="RETAINED_LOCKED_WASMKIT_111":
            assert hashlib.sha256(raw).hexdigest()==m["selector_evidence"]["source_sha256"]
        elif k=="TARGETED_NATIVE_RECEIPT_PENDING": assert src=="tests/normative_final_resolver.wat"
        else: raise AssertionError(k)
        parsed.append(dict(id=r["id"],source=src,export=r["export"],expected=r["expected"],disposition=k))
    assert len(sources)==14 and counts==m["counts"]
    assert len({(r["source"],r["export"]) for r in rows})==49
    pending=[r for r in rows if r["disposition"]=="TARGETED_NATIVE_RECEIPT_PENDING"]
    assert [r["id"] for r in pending]==[25,54]
    assert len({(r["source"],r["export"],r["expected"]) for r in pending})==1
    # Standalone module in a temporary directory, with no production or oracle imports.
    wat=out/"resolver.wat"; wasm=out/"resolver.wasm"
    wat.write_bytes(locked(pending[0]["source"],pending[0]["current_blob"]))
    run(["wat2wasm",str(wat),"-o",str(wasm)],out,"compile")
    run(["wasm-validate",str(wasm)],out,"validate")
    output=run(["wasmkit","run",str(wasm),pending[0]["export"]],out,"resolver")
    assert re.fullmatch(rb"\[(?:I32|i32|WasmTypes\.Value\.i32)\(1\)\]",output.strip()),output
    assert locked("src/calendar_production.wat",m["production_blob"])==production
    for r in pending: parsed[r["id"]-1]["disposition"]="TARGETED_NATIVE_RECEIPT_PASS"
    summary=dict(project_id=m["project_id"],classification="RECONSTRUCTED_CONTEXT_NOT_ORIGINAL",records_verified=56,unique_commands=49,source_locks=sources,retained_identical=50,retained_prior_native=4,new_native_commands=1,new_native_records=2,red_reverse_diff_exact=True,save_rerun=False,stage02_accepted=False,rows=parsed)
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print("STAGE01_REGRESSION_RECEIPT_PASS: 56 records; 1 new unique Native invocation",flush=True)
if __name__=="__main__":
    if len(sys.argv)!=2 or not __debug__: raise SystemExit("usage: script OUTPUT_DIR")
    main(pathlib.Path(sys.argv[1]).resolve())
