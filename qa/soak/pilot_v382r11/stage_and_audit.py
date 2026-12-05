"""R11: stage the exact R10 archives; audit a separate disposable Windows tree. No target code execution."""
import argparse, json, os, shutil, subprocess, sys, tempfile, zipfile, stat
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"pilot_v382r10"))
import verify_stage as v
def main():
    p=argparse.ArgumentParser()
    for name in ("baseline","jdk","compiler","evidence"):
        p.add_argument("--"+name,required=True,type=Path)
    a=p.parse_args()
    a.evidence=a.evidence.resolve()
    a.evidence.mkdir(parents=True,exist_ok=True)
    v.check(os.name=="nt" and os.environ.get("GITHUB_ACTIONS")=="true","Windows CI only")
    root=None
    result={"schema":"V382R11_STAGING_AND_HANDLE_AUDIT/1","status":"NOT_ACCEPTED","qualification":False,"native_date_calls":0,"whole_year_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True,"github_sha":os.environ.get("GITHUB_SHA"),"run_id":os.environ.get("GITHUB_RUN_ID")}
    try:
        v.check(v.digest(a.baseline)==v.PIN,"baseline pin")
        root=Path(tempfile.mkdtemp(prefix="v382r11-",dir="C:\\"))
        stages={}
        with zipfile.ZipFile(a.baseline) as z:
            for name,pin,size,member,mhash,count,total in v.SPECS:
                raw=z.read(member)
                v.check(v.shab(raw)==mhash,"member pin")
                if name=="compiler":size=80024303
                stages[name]=v.stage(getattr(a,name),root/name,v.inventory(json.loads(raw),count,total),pin,size)
        result["stages"]=stages
        (a.evidence/"staging-before.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
        ps=Path(__file__).with_name("audit_acl.ps1").resolve()
        proc=subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-ExecutionPolicy","Bypass","-File",str(ps),"-StageRoot",str(root),"-EvidenceRoot",str(a.evidence)],timeout=460,check=False)
        result["probe_exit"]=proc.returncode
        # Full independent enumeration of the remaining tree, even after negative probe result.
        v.START=__import__("time").monotonic()
        for name,s in stages.items():
            expected={x["path"]:(x["bytes"],x["sha256"]) for x in s["inventory"]}
            seen={}; dirs=set()
            def fail(e):raise e
            for base,dd,ff in os.walk(root/name,followlinks=False,onerror=fail):
                for n in dd+ff:
                    q=Path(base)/n; st=q.lstat();rel=q.relative_to(root/name).as_posix()
                    v.check(not getattr(st,"st_file_attributes",0)&0x400,"reparse")
                    if stat.S_ISDIR(st.st_mode):dirs.add(rel)
                    else:
                        v.check(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"file identity/alias")
                        seen[rel]=(st.st_size,v.digest(q))
            v.check(seen==expected and dirs==set(s["directories"]),"post-probe inventory mismatch")
        result["post_probe_inventory"]="PASS"
        v.check(proc.returncode==0,"ACL probe not accepted")
        result["status"]="STAGED_JDK_COMPILER_HANDLE_PROBE_PASS_NOT_ADMITTED"
    except Exception as e:
        result["error"]=str(e)
        raise
    finally:
        try:
            if root is not None:shutil.rmtree(root)
            result["stage_cleanup"]="PASS" if root is None or not root.exists() else "FAILED"
        except Exception as e:
            result["stage_cleanup"]="FAILED";result["cleanup_error"]=str(e)
        if result["stage_cleanup"]!="PASS":result["status"]="NOT_ACCEPTED"
        (a.evidence/"result.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    v.check(result["status"].endswith("PASS_NOT_ADMITTED"),"not accepted")
if __name__=="__main__":main()
