"""Detached Windows Job owner, observer-crash recovery, QA fixture only.
The observer owns no converter/job handles. The owner retains the v282 job.
Owner failure is fail-closed, not an automatic retry. No native launch entry.
"""
from pathlib import Path
import ctypes as c
from ctypes import wintypes as w
import hashlib,json,os,subprocess,sys,time,uuid
from win_non_killing import run_observed,stamp,digest,bind,close,wait
from native_plan import require_native_admission
SCHEMA="SOAK_V284_DETACHED_OWNER/1"
FIXTURE="import os,time;print(os.getpid(),flush=True);time.sleep(8);print('DONE',flush=True)"
SELF=Path(__file__).resolve()
def canonical(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf8")
def sha(b):return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read(path):
    return json.loads(Path(path).read_bytes())
def publish(path,x):
    path=Path(path);tmp=path.with_name(path.name+".part")
    with tmp.open("xb") as f:
        f.write(canonical(x));f.flush();os.fsync(f.fileno())
    # Windows rename fails if destination exists; never overwrite evidence.
    os.rename(tmp,path)
def process_creation(pid):
    op=bind("OpenProcess",w.HANDLE,w.DWORD,w.BOOL,w.DWORD)
    h=op(0x1000|0x100000,False,pid)
    if not h:return None
    try:
        return stamp(h) if wait(h,0)==258 else None
    finally:close(h)
def pinned_request(root):
    r=read(root/"request.json")
    require(set(r)=={"schema","scope","nonce","owner_sha256","backend_sha256","runtime_sha256","argv","native_dispatch"},"invalid request")
    require(r["schema"]==SCHEMA and r["scope"]=="SYNTHETIC_ONLY" and r["native_dispatch"] is False,"native dispatch forbidden")
    from win_non_killing import __file__ as backend
    require(r["owner_sha256"]==digest(SELF) and r["backend_sha256"]==digest(backend),"owner/backend changed")
    require(r["runtime_sha256"]==digest(sys.executable),"runtime changed")
    require(r["argv"]==[str(Path(sys.executable).resolve()),"-I","-B","-c",FIXTURE],"fixture command changed")
    return r
def identity(root,request):
    i=read(root/"owner.json")
    require(i["request_sha256"]==sha(canonical(request)) and i["nonce"]==request["nonce"],"owner request binding changed")
    require(type(i["pid"]) is int and i["pid"]>0 and type(i["creation_filetime"]) is int and i["creation_filetime"]>0,"invalid owner identity")
    return i
def check_go(root,i):
    require(read(root/"GO.json")==i,"GO does not bind owner")
def worker(root):
    r=pinned_request(root)
    pid=os.getpid();creation=process_creation(pid)
    require(creation is not None,"owner OS identity absent")
    i={"pid":pid,"creation_filetime":creation,"nonce":r["nonce"],"request_sha256":sha(canonical(r))}
    publish(root/"owner.json",i)
    until=time.monotonic()+20
    while not (root/"GO.json").is_file():
        if time.monotonic()>=until:
            publish(root/"blocked.json",{"status":"NO_DURABLE_GO","native_calls":0})
            return 12
        time.sleep(.05)
    check_go(root,i)
    work=root/"child";work.mkdir(exist_ok=False)
    try:
        report=run_observed(r["argv"],work,b"")
        require(pinned_request(root)==r,"request changed")
        receipt={"schema":SCHEMA,"request_sha256":sha(canonical(r)),"owner":i,
          "process_sha256":digest(work/"process.json"),"identity_sha256":digest(work/"identity.json"),
          "stdout_sha256":digest(work/"stdout.bin"),"stderr_sha256":digest(work/"stderr.bin"),
          "status":report["status"],"native_calls":0,"whole_year_credit":0}
        publish(root/"DONE.json",receipt)
        return 0 if report["status"]=="EXITED" else 11
    except Exception as e:
        publish(root/"blocked.json",{"status":"OWNER_FAILED","error":str(e)[:500],"native_calls":0})
        return 11
def start(root):
    root=Path(root).resolve(strict=True)
    # Existing immutable request means no automatic second owner, even if dead.
    from win_non_killing import __file__ as backend
    r={"schema":SCHEMA,"scope":"SYNTHETIC_ONLY","native_dispatch":False,"nonce":uuid.uuid4().hex,
      "owner_sha256":digest(SELF),"backend_sha256":digest(backend),"runtime_sha256":digest(sys.executable),
      "argv":[str(Path(sys.executable).resolve()),"-I","-B","-c",FIXTURE]}
    publish(root/"request.json",r)
    with (root/"owner-stdout.log").open("xb") as out,(root/"owner-stderr.log").open("xb") as err:
        proc=subprocess.Popen([sys.executable,"-B",str(SELF),"worker",str(root)],stdin=subprocess.DEVNULL,stdout=out,stderr=err,
           close_fds=True,creationflags=subprocess.DETACHED_PROCESS|subprocess.CREATE_NEW_PROCESS_GROUP)
    until=time.monotonic()+15
    while not (root/"owner.json").is_file():
        if proc.poll() is not None or time.monotonic()>=until:raise RuntimeError("owner handshake incomplete; no retry")
        time.sleep(.05)
    i=identity(root,r)
    require(i["pid"]==proc.pid and process_creation(proc.pid)==i["creation_filetime"],"owner identity mismatch")
    publish(root/"GO.json",i)
    return i
def verify_done(root,r,i):
    d=read(root/"DONE.json");work=root/"child";report=read(work/"process.json");child=read(work/"identity.json")
    require(d["schema"]==SCHEMA and d["owner"]==i and d["request_sha256"]==sha(canonical(r)),"DONE identity mismatch")
    for k,n in (("process_sha256","process.json"),("identity_sha256","identity.json"),("stdout_sha256","stdout.bin"),("stderr_sha256","stderr.bin")):
        require(d[k]==digest(work/n),"DONE member changed "+n)
    require(d["status"]==report["status"]=="EXITED" and report["exit_code"]==0,"owner child did not complete successfully")
    require(report["argv"]==r["argv"] and report["exe_sha256_before"]==report["exe_sha256_after"]==r["runtime_sha256"],"executable binding mismatch")
    require(report["pid"]==child["pid"] and report["creation_filetime"]==child["creation_filetime"],"child identity changed")
    require(report["job_assigned_before_resume"] is True and report["cleanup_exit_confirmed"] is True and report["killed_for_slowness"] is False,"process lifecycle invalid")
    require(report["stdout_sha256"]==d["stdout_sha256"] and report["stderr_sha256"]==d["stderr_sha256"],"process stream mismatch")
    require((work/"stdout.bin").read_text().splitlines()==[str(child["pid"]),"DONE"] and (work/"stderr.bin").read_bytes()==b"","fixture output invalid")
    require(d["native_calls"]==d["whole_year_credit"]==0,"invalid credit")
    return {"status":"FINISHED_QA_OWNER_REPLAY","owner":i,"child":child,"new_processes":0,"native_calls":0,"whole_year_credit":0}
def observe(root):
    """Read-only adoption snapshot. Never launches, restarts, or kills anything."""
    root=Path(root).resolve(strict=True);r=pinned_request(root);i=identity(root,r);check_go(root,i)
    observed=process_creation(i["pid"])
    if observed is not None:require(observed==i["creation_filetime"],"owner PID reused")
    if (root/"DONE.json").is_file():return verify_done(root,r,i)
    if (root/"blocked.json").is_file():raise RuntimeError("owner blocked; preserve evidence")
    require(observed is not None,"owner absent without DONE; no relaunch")
    child_path=root/"child"/"identity.json"
    child=read(child_path) if child_path.is_file() else None
    live=False
    if child is not None:
        actual=process_creation(child["pid"])
        if actual is not None:
            require(actual==child["creation_filetime"],"child PID reused")
            live=True
    return {"status":"LIVE_OWNER_ADOPTED","owner":i,"child":child,"child_live":live,
       "new_processes":0,"native_calls":0,"whole_year_credit":0}
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="worker":raise SystemExit(worker(Path(sys.argv[2]).resolve(strict=True)))
    raise SystemExit("No native launch interface")
