#!/usr/bin/env python3
"""Fresh-process 2-GiB/120-s numeric-only candidate differential; names are not graded."""
import hashlib, json, os, pwd, subprocess, sys, time, uuid
from pathlib import Path

BASE = "67525d059056cb06e05a0c94983848a26cdc98f0"
LIMIT, WALL = 2147483648, 120
ROOT = Path("/sys/fs/cgroup")
REPO = Path(__file__).resolve().parents[2]
QA = REPO / "qa/post55"

def read(p): return p.read_text().strip()
def write(p, v): p.write_text(str(v) + "\n")
def events(p): return {k:int(v) for k,v in (line.split() for line in read(p).splitlines())}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def verify(path):
    e=json.loads(path.read_text()); c=json.loads((QA/"corpus.json").read_text())
    if e.get("schema")!="post55-independent-numeric-expected-v1" or e.get("source_sha")!=BASE:
        raise RuntimeError("frozen expected schema/source mismatch")
    if e.get("catalog_names")!="NOT_APPROVED_OR_MAPPED":
        raise RuntimeError("catalog names are not approved for grading")
    if subprocess.run(["git","merge-base","--is-ancestor",BASE,"HEAD"],cwd=REPO).returncode:
        raise RuntimeError("frozen source commit is not an ancestor of candidate HEAD")
    if set(e["source_sha256"])!={"corpus.json","phase_oracle.js","partial_date_oracle.js","date_oracle.js","bounded_oracle.py"}:
        raise RuntimeError("frozen source manifest file set changed")
    if subprocess.run(["git","diff","--quiet",BASE,"HEAD","--","pastafari"],cwd=REPO).returncode:
        raise RuntimeError("production module changed after freeze")
    for f,h in e["source_sha256"].items():
        if sha(QA/f)!=h: raise RuntimeError("frozen source hash mismatch: "+f)
    lim=c["limits"]
    if c["expected_status"]!="NOT_GENERATED" or c["fields"]!=["year_number","cutlet_name","day_in_cutlet","month_name","day_in_month"]:
        raise RuntimeError("corpus contract changed")
    if (lim["wall_seconds"],lim["process_group_memory_bytes"],lim["sequential"],lim["retries"],lim["first_timeout_or_oom"])!=(WALL,LIMIT,True,0,"STOP_REMAINDER_NOT_RUN"):
        raise RuntimeError("corpus execution policy changed")
    cases=e["cases"]
    if len(cases)!=31 or [(x["id"],x["A"],x["T"]) for x in cases]!=[(x["id"],x["A"],x["T"]) for x in c["cases"]]:
        raise RuntimeError("expected order differs from frozen corpus")
    if len({(x["A"],x["T"]) for x in cases})!=31: raise RuntimeError("duplicate input pair")
    for i,x in enumerate(cases,1):
        v=x["indices"]
        if x["id"]!=f"{i:02}" or len(v)!=5 or not isinstance(v[0],str) or any(type(n)!=int or n<1 for n in v[1:]):
            raise RuntimeError("invalid expected numeric record")
    return e

def main():
    if len(sys.argv)==3 and sys.argv[1]=="--verify-only":
        e=verify(Path(sys.argv[2]))
        print("POST55_FROZEN_INPUT_VERIFICATION_PASS CASES=31 SOURCE_FILES=5 CATALOG_NAMES=NOT_APPROVED")
        return
    if os.geteuid()!=0 or len(sys.argv)!=5: raise RuntimeError("usage: sudo bounded_candidate.py USER ABS_BIN ABS_EXPECTED EVIDENCE_DIR")
    user=pwd.getpwnam(sys.argv[1]); binary=Path(sys.argv[2]); ep=Path(sys.argv[3]); out=Path(sys.argv[4]).resolve()
    if user.pw_uid==0 or not binary.is_absolute() or not binary.is_file() or not ep.is_file(): raise RuntimeError("invalid runner/binary/expected file")
    expected=verify(ep); out.mkdir(parents=True,exist_ok=False)
    if "memory" not in read(ROOT/"cgroup.controllers").split(): raise RuntimeError("cgroup-v2 memory controller unavailable")
    if "memory" not in read(ROOT/"cgroup.subtree_control").split(): write(ROOT/"cgroup.subtree_control","+memory")
    parent=ROOT/("post55-candidate-"+uuid.uuid4().hex); parent.mkdir(); done=[]
    def run(label,argv):
        cg=parent/label; cg.mkdir(); proc=None; start=time.monotonic(); rec={"case":label,"deadline_seconds":WALL}
        try:
            for k,v in (("memory.max",LIMIT),("memory.swap.max",0),("memory.oom.group",1)):
                write(cg/k,v)
                if read(cg/k)!=str(v): raise RuntimeError("cgroup readback mismatch: "+k)
                rec[k]=read(cg/k)
            before=events(cg/"memory.events")
            def enter():
                os.setsid(); write(cg/"cgroup.procs",os.getpid()); os.initgroups(user.pw_name,user.pw_gid); os.setgid(user.pw_gid); os.setuid(user.pw_uid)
            env={"PATH":"/usr/bin:/bin","HOME":user.pw_dir,"LANG":"C.UTF-8"}; timed=False
            with (out/(label+".stdout")).open("wb") as so,(out/(label+".stderr")).open("wb") as se:
                proc=subprocess.Popen(argv,cwd=REPO,env=env,stdout=so,stderr=se,preexec_fn=enter)
                try: proc.wait(timeout=max(.001,WALL-(time.monotonic()-start)))
                except subprocess.TimeoutExpired: timed=True
                orphan=not timed and events(cg/"cgroup.events")["populated"]!=0
                write(cg/"cgroup.kill",1); proc.wait(timeout=10)
            end=time.monotonic()+10
            while events(cg/"cgroup.events")["populated"]:
                if time.monotonic()>=end: raise RuntimeError("cgroup failed to empty")
                time.sleep(.02)
            after=events(cg/"memory.events"); delta={k:v-before.get(k,0) for k,v in after.items()}
            peak=int(read(cg/"memory.peak"))
            oom=any(delta.get(k,0)>0 for k in ("oom","oom_kill","oom_group_kill"))
            rec.update(exit=proc.returncode,elapsed_seconds=round(time.monotonic()-start,3),memory_peak=peak,memory_events_before=before,memory_events_after=after,memory_events_delta=delta,populated=0,orphan_after_parent=orphan)
            rec["status"]="OOM" if oom else "TIMEOUT" if timed else "FAIL" if orphan or proc.returncode!=0 or peak>LIMIT else "PASS"
            print(json.dumps(rec),flush=True); return rec
        finally:
            write(cg/"cgroup.kill",1)
            if proc is not None: proc.wait(timeout=10)
            end=time.monotonic()+10
            while events(cg/"cgroup.events")["populated"]:
                if time.monotonic()>=end: raise RuntimeError("cgroup cleanup failed")
                time.sleep(.02)
            cg.rmdir(); (out/(label+".json")).write_text(json.dumps(rec,indent=2)+"\n")
    try:
        write(parent/"cgroup.subtree_control","+memory")
        for i,c in enumerate(expected["cases"]):
            label="candidate-"+c["id"]; rec=run(label,[str(binary),c["A"],c["T"]])
            lines=(out/(label+".stdout")).read_text().splitlines()
            matches=[x for x in lines if x.startswith("POST55_CANDIDATE_RESULT=")]
            actual=None
            if rec["status"]=="PASS" and len(matches)==1:
                parts=matches[0].split("=",1)[1].split(",")
                if len(parts)==5:
                    try: actual=[parts[0],int(parts[1]),int(parts[2]),int(parts[3]),int(parts[4])]
                    except ValueError: pass
            if rec["status"]!="PASS" or actual!=c["indices"]:
                rec.update(status=rec["status"] if rec["status"]!="PASS" else "MISMATCH",expected=c["indices"],actual=actual)
                (out/(label+".json")).write_text(json.dumps(rec,indent=2)+"\n")
                (out/"incomplete.json").write_text(json.dumps({"completed":done,"failure":rec,"remaining_not_run":expected["cases"][i+1:]},ensure_ascii=False,indent=2)+"\n")
                raise RuntimeError("candidate stopped at "+label)
            done.append({"id":c["id"],"A":c["A"],"T":c["T"],"indices":actual,"status":"PASS"})
        summary={"status":"PASS","cases":"31/31","fields":"155/155","expected_sha256":sha(ep),"expected_source_sha":expected["source_sha"],"candidate_head":subprocess.check_output(["git","rev-parse","HEAD"],cwd=REPO,text=True).strip(),"catalog_names":"NOT_GRADED_NOT_APPROVED","results":done}
        (out/"candidate-summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
        print("POST55_NUMERIC_CANDIDATE_PASS CASES=31/31 FIELDS=155/155 NAMES=NOT_GRADED",flush=True)
    finally:
        write(parent/"cgroup.kill",1); end=time.monotonic()+10
        while events(parent/"cgroup.events")["populated"]:
            if time.monotonic()>=end: raise RuntimeError("parent cgroup failed to empty")
            time.sleep(.02)
        parent.rmdir()

if __name__=="__main__": main()
