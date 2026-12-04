"""External watchdog and sampled RSS cap; one fresh process per batch."""
import json, os, pathlib, signal, subprocess, sys, time
out=pathlib.Path(sys.argv[1])
cap=1024*1024*1024
results=[]
for count in (1,10,100):
    # Measured 100-step traversal needs about 207s; keep a bounded 240s watchdog.
    watchdog_s=240 if count==100 else 60
    started=time.monotonic()
    peak=0
    reason=None
    with (out/f"batch-{count}.jsonl").open("wb") as stdout, (out/f"batch-{count}.stderr").open("wb") as stderr:
        p=subprocess.Popen(["node","--max-old-space-size=256","tests/stage02_b03_native_traversal.mjs",str(out/"oracle.wasm"),str(count)],stdout=stdout,stderr=stderr,start_new_session=True)
        while p.poll() is None:
            try:
                for line in pathlib.Path(f"/proc/{p.pid}/status").read_text().splitlines():
                    if line.startswith(("VmRSS:","VmHWM:")):
                        peak=max(peak,int(line.split()[1])*1024)
            except (FileNotFoundError,ProcessLookupError):
                pass
            if peak>=cap or time.monotonic()-started>=watchdog_s:
                reason="rss_limit" if peak>=cap else "timeout"
                try: os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                break
            time.sleep(0.02)
        rc=p.wait(timeout=5)
    lines=(out/f"batch-{count}.jsonl").read_text().splitlines()
    rows=[]
    for line in lines:
        try: rows.append(json.loads(line))
        except json.JSONDecodeError: break
    completed=(rc==0 and reason is None and len(rows)==count+2 and rows[-1].get("completed") is True and rows[-1].get("batch")==count)
    receipt=dict(batch=count,pid=p.pid,exit=rc,reason=reason,elapsed_s=time.monotonic()-started,peak_sampled_rss_bytes=peak,rss_cap_bytes=cap,watchdog_s=watchdog_s,completed=completed,trace_records=sum("step" in row for row in rows))
    results.append(receipt)
    print(json.dumps(receipt),flush=True)
    (out/"receipts.json").write_text(json.dumps(results,indent=2)+"\n")
sys.exit(0 if all(r["completed"] for r in results) else 1)
