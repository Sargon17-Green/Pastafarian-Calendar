#!/usr/bin/env python3
"""Compile and test the exact tracked production entrypoint; no QA WAT overlay."""
import hashlib,json,pathlib,subprocess,sys,os,signal,time
import run_stage02_b06_boundary_qa as base

def main():
    out=pathlib.Path(sys.argv[1]).resolve()
    out.mkdir(parents=True,exist_ok=True)
    expected,oracle_receipt=base.build_expected_bounded(out)
    year=expected["years"][1]
    offset=year["length"]//2
    word=year["weave_word"]; mid=word[offset]; cursor=0
    for k,part in enumerate(year["cutlet_partition"]):
        start=year["gate_offsets"][cursor]; cursor+=part; end=year["gate_offsets"][cursor]
        if start<=offset<end:
            fields=[str(year["year"]),year["cutlet_names"][k],offset-start+1,year["month_names"][mid-1],word[:offset+1].count(mid)]
            break
    else: raise RuntimeError("independent interior coverage")
    expected["cases"].append({"label":"new-interior","target":year["open_day"]+offset+1,"year":year["year"],"expected":fields})
    ep=out/"boundary-expected.json"
    ep.write_text(json.dumps(expected,sort_keys=True)+"\n")
    (out/"oracle-receipt.json").write_text(json.dumps(oracle_receipt,sort_keys=True)+"\n")
    source=pathlib.Path("src/calendar_production.wat")
    wasm=out/"calendar_production.wasm"
    (out/"build.json").write_text(json.dumps(base.compile_variant(source,wasm,out),sort_keys=True)+"\n")
    cmd=["node","--max-old-space-size=256","tests/stage02_production_entrypoint.mjs",str(wasm),str(ep)]
    start=time.monotonic(); peak=0; limit=1024**3; timeout=False; over=False
    with (out/"native.stdout.jsonl").open("w") as so,(out/"native.stderr").open("w") as se:
        proc=subprocess.Popen(cmd,stdout=so,stderr=se,start_new_session=True)
        while proc.poll() is None:
            peak=max(peak,base.rss_bytes(proc.pid) or 0)
            timeout=time.monotonic()-start>180; over=peak>limit
            if timeout or over:
                try: os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                break
            time.sleep(.05)
        rc=proc.wait(timeout=5)
    receipt=dict(exit=rc,wall_seconds=time.monotonic()-start,peak_sampled_rss_bytes=peak,rss_limit=limit,watchdog=180,timed_out=timeout,over_limit=over,sha=os.environ["GITHUB_SHA"],stage02_accepted=False)
    (out/"native-receipt.json").write_text(json.dumps(receipt,sort_keys=True)+"\n")
    if rc or timeout or over or (out/"native.stderr").stat().st_size: raise RuntimeError(receipt)
    rows=[json.loads(x) for x in (out/"native.stdout.jsonl").read_text().splitlines()]
    assert len(rows)==6 and rows[-1]["cases"]==5 and rows[-1]["stage02_accepted"] is False
    print(json.dumps(rows[-1],sort_keys=True))
if __name__=="__main__": main()
