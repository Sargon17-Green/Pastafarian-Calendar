"""Stage and audit exact archived R17.1 bytes; no target interpreter execution."""
import argparse,hashlib,json,os,stat,subprocess,sys,tempfile,zipfile,shutil,time,re
from pathlib import Path,PurePosixPath
OUTER="f657b2ee55272ce649f1226925e7295fe0d22ffc2c66f8293df717f998ecfb92"
INNER="afa67fcbf1df957ce167d064b0a15fbfb5bfcabce67ddd78b3eb5d80205751ce"
CLOSURE="623ea24dffa311278b5bb834c506291bf8e4350c4206f9a1f931dc120698c7de"
SOURCE="3241ecad34dfa6daec990fbbb190c908a0e15e40"
def check(ok,msg):
    if not ok:raise RuntimeError(msg)
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def canonical(o):
    return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
def safe(name):
    p=PurePosixPath(name)
    check(name and p.as_posix()==name and not p.is_absolute() and ".." not in p.parts and "\\" not in name and ":" not in name,"unsafe name "+name)
    for part in p.parts:
        check(not part.endswith((" ",".")) and not re.search(r'[<>:"|?*\x00-\x1f]',part) and not re.fullmatch(r"(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?",part,re.I),"unsafe Windows member "+name)
def inventory(root):
    seen={};dirs=set();started=time.monotonic()
    def fail(e):raise e
    for base,dd,ff in os.walk(root,followlinks=False,onerror=fail):
        for n in dd+ff:
            p=Path(base)/n;s=p.lstat();rel=p.relative_to(root).as_posix()
            check(time.monotonic()-started<120 and len(seen)+len(dirs)<6100,"inventory bounds")
            check(not getattr(s,"st_file_attributes",0)&0x400,"reparse "+rel)
            if stat.S_ISDIR(s.st_mode):dirs.add(rel)
            else:
                check(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"nonregular/hardlink "+rel)
                seen[rel]=(s.st_size,digest(p))
    return seen,dirs
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--artifact",type=Path,required=True);p.add_argument("--evidence",type=Path,required=True)
    a=p.parse_args();out=a.evidence.resolve();out.mkdir(parents=True,exist_ok=True)
    check(os.name=="nt" and os.environ.get("GITHUB_ACTIONS")=="true" and sys.version_info[:3]==(3,12,10),"CI audit environment")
    result={"schema":"V382R18_PYTHON_TREE_ISOLATION/1","status":"NOT_ACCEPTED","qualification":False,"native_date_calls":0,"whole_year_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True,"sourceArtifact":16012730122,"sourceRun":47707764419,"sourceCommit":SOURCE,"githubSha":os.environ.get("GITHUB_SHA"),"runId":os.environ.get("GITHUB_RUN_ID"),"candidateInterpreterInvocations":0,"installerInvocations":0}
    root=None
    try:
        check(a.artifact.stat().st_size==48033437 and digest(a.artifact)==OUTER,"outer artifact pin")
        with zipfile.ZipFile(a.artifact) as z:
            check(len(z.namelist())==29 and len(set(z.namelist()))==29 and z.testzip() is None,"outer ZIP integrity")
            j=lambda n:json.loads(z.read(n))
            inv=j("inventory-before.json");check(inv==j("inventory-after.json"),"unstable source inventory")
            cm=j("installed-manifest.json");ar=j("candidate-archive.json");summary=j("candidate-inventory-summary.json");receipt=j("result.json")
            check(receipt["githubSha"]==SOURCE and receipt["runId"]=="47707764419" and receipt["status"]=="OFFLINE_PINNED_INSTALL_AND_FULL_INVENTORY_ARCHIVED_NOT_ADMITTED","source receipt")
            rows=sorted(cm["files"],key=lambda r:r["path"]);dirs=sorted(cm["directories"])
            check(rows==inv["files"] and len(rows)==5525 and len(dirs)==517 and sum(r["bytes"] for r in rows)==150105923,"source manifest counts")
            check(hashlib.sha256(canonical(rows)).hexdigest()==CLOSURE==ar["inventoryClosure"]==summary["closure"]==inv["sha256"],"source closure")
            raw=z.read("candidate-tree.zip")
            check(len(raw)==46732870 and hashlib.sha256(raw).hexdigest()==INNER==ar["archiveSha256"],"inner pin")
        expected={r["path"]:(r["bytes"],r["sha256"]) for r in rows}
        check(len(expected)==len(rows) and len(set(dirs))==len(dirs) and len({n.casefold() for n in list(expected)+dirs})==6042,"unique members")
        for n in list(expected)+dirs:safe(n)
        root=Path(tempfile.mkdtemp(prefix="v382r18-",dir="C:\\"))
        target=root/"python";target.mkdir()
        import io
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            names=z.namelist();check(len(names)==6042 and set(names)==set(expected)|{d+"/" for d in dirs},"inner names")
            for d in dirs:
                check(z.getinfo(d+"/").is_dir(),"directory type")
                (target/d).mkdir(parents=True,exist_ok=True)
            for n,(size,sha) in expected.items():
                info=z.getinfo(n);check(not info.is_dir() and info.file_size==size,"member size "+n)
                data=z.read(n);check(hashlib.sha256(data).hexdigest()==sha,"member bytes "+n)
                with (target/n).open("xb") as f:f.write(data)
        check(inventory(target)==(expected,set(dirs)),"staged inventory")
        result["sourceOuterSha256"]=OUTER;result["sourceInnerSha256"]=INNER;result["closure"]=CLOSURE
        result["pre_probe_inventory"]="PASS";result["fileCount"]=len(rows);result["directoryCount"]=len(dirs)
        (out/"staging-before.json").write_bytes(canonical({"root":str(root),"inventory":rows,"directories":dirs,"closure":CLOSURE})+b"\n")
        ps=Path(__file__).with_name("audit_acl.ps1").resolve()
        proc=subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-ExecutionPolicy","Bypass","-File",str(ps),"-StageRoot",str(root),"-EvidenceRoot",str(out)],timeout=460,check=False)
        result["probe_exit"]=proc.returncode
        check(inventory(target)==(expected,set(dirs)),"post-probe inventory mismatch")
        result["post_probe_inventory"]="PASS"
        check(proc.returncode==0,"ACL probe not accepted")
        acl=json.loads((out/"acl-summary.json").read_text(encoding="utf-8-sig"))
        check(acl["objects"]==6045 and acl["controls"]==30 and acl["localUserCleanup"]=="PASS" and not acl["problems"],"ACL summary")
        result["status"]="EXACT_STAGED_PYTHON_HANDLE_PROBE_PASS_NOT_ADMITTED"
    except Exception as e:
        result["error"]=str(e);raise
    finally:
        try:
            if root is not None:shutil.rmtree(root)
            result["stage_cleanup"]="PASS" if root is None or not root.exists() else "FAILED"
        except Exception as e:
            result["stage_cleanup"]="FAILED";result["cleanup_error"]=str(e)
        if result["stage_cleanup"]!="PASS":result["status"]="NOT_ACCEPTED"
        (out/"result.json").write_bytes(canonical(result)+b"\n")
    check(result["status"]=="EXACT_STAGED_PYTHON_HANDLE_PROBE_PASS_NOT_ADMITTED","not accepted")
if __name__=="__main__":main()
