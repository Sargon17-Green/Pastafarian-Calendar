#!/usr/bin/env python3
"""Запуск одного нативного процесу зі строгими обмеженнями часу й RSS та збереженням доказів."""
import argparse, json, os, signal, subprocess, time
from pathlib import Path


def tree_rss(pid, seen=None):
    if seen is None: seen=set()
    if pid in seen: return 0
    seen.add(pid)
    try:
        status=Path(f"/proc/{pid}/status").read_text(encoding="ascii")
        rss=next((int(line.split()[1]) for line in status.splitlines() if line.startswith("VmRSS:")),0)
        children=Path(f"/proc/{pid}/task/{pid}/children").read_text(encoding="ascii").split()
        return rss+sum(tree_rss(int(child),seen) for child in children)
    except (FileNotFoundError,ProcessLookupError,PermissionError,ValueError):
        return 0


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--label",required=True)
    p.add_argument("--stdout",required=True,type=Path)
    p.add_argument("--seconds",required=True,type=float)
    p.add_argument("--max-rss-kib",required=True,type=int)
    p.add_argument("command",nargs=argparse.REMAINDER)
    a=p.parse_args()
    command=list(a.command)
    if command and command[0]=="--": command=command[1:]
    if not command: p.error("Після -- немає команди")
    output=a.stdout.resolve(); output.parent.mkdir(parents=True,exist_ok=True)
    metrics=output.with_suffix(output.suffix+".os-time")
    result_path=output.with_suffix(output.suffix+".resource.json")
    timed=["/usr/bin/time","-f","%e %U %S %M %x","-o",str(metrics),*command]
    begin=time.monotonic(); peak=0; reason=None
    with output.open("wb") as out:
        proc=subprocess.Popen(timed,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
        while proc.poll() is None:
            peak=max(peak,tree_rss(proc.pid))
            elapsed=time.monotonic()-begin
            if elapsed>=a.seconds: reason="WALL_TIMEOUT"
            elif peak>a.max_rss_kib: reason="PROCESS_TREE_RSS_LIMIT"
            if reason:
                try: os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                break
            time.sleep(0.05)
        rc=proc.wait()
    elapsed=time.monotonic()-begin
    wall=user=system=os_rss=child_exit=None
    if metrics.exists():
        f=metrics.read_text(encoding="ascii").split()
        if len(f)==5: wall,user,system=map(float,f[:3]); os_rss,child_exit=int(f[3]),int(f[4])
    measured=max(peak,os_rss or 0)
    passed=(reason is None and rc==0 and child_exit==0 and elapsed<=a.seconds and
            os_rss is not None and 0<measured<=a.max_rss_kib)
    report={"label":a.label,"command":command,"wrapper_exit":rc,"child_exit":child_exit,
            "wall_seconds_monotonic":elapsed,"os_wall_seconds":wall,"user_seconds":user,
            "system_seconds":system,"cpu_percent":(100*(user+system)/wall if wall and user is not None and system is not None else None),
            "sampled_process_tree_peak_rss_kib":peak,"os_peak_rss_kib":os_rss,
            "measured_peak_rss_kib":measured,"wall_limit_seconds":a.seconds,
            "rss_limit_kib":a.max_rss_kib,"reason":reason,"passed":passed}
    result_path.write_text(json.dumps(report,sort_keys=True)+"\n",encoding="utf-8")
    print(f"{a.label}_RESOURCE_GATE={'PASS' if passed else 'FAIL'}")
    print(json.dumps(report,sort_keys=True))
    return 0 if passed else 1


if __name__=="__main__": raise SystemExit(main())
