"""Windows-only synthetic detached owner for the named TSV9 transport.
The child only echoes one archived historical row. It never invokes F(c,t),
a converter, or any calendar implementation.
"""
from pathlib import Path
import hashlib,json,os,sys,time,uuid,subprocess
from win_non_killing import run_observed,digest
from detached_owner import process_creation,publish as atomic_publish
from native_plan import require_native_admission

SCHEMA="SOAK_V298_NAMED_OWNER_FIXTURE/1"
SELF=Path(__file__).resolve()
MEMBERS=("stdin.bin","identity.json","process.json","stdout.bin","stderr.bin")

def canonical(x):
    return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")
def sha(b):return hashlib.sha256(b).hexdigest()
def read(path):return json.loads(Path(path).read_bytes())
def require(ok,msg):
    if not ok:raise ValueError(msg)
def fixture_code(raw_hex,stdin_hex):
    return ("import sys,time;"
      "raw=bytes.fromhex('"+raw_hex+"');expected=bytes.fromhex('"+stdin_hex+"');"
      "actual=sys.stdin.buffer.read();assert actual==expected;"
      "time.sleep(6.0);sys.stdout.buffer.write(raw);sys.stdout.buffer.flush()")
def argv_for(fx):
    return [str(Path(sys.executable).resolve()),"-I","-B","-c",fixture_code(fx["raw_hex"],fx["stdin_hex"])]
def pinned_request(root):
    fx=read(root/"fixture.json")
    raw=bytes.fromhex(fx["raw_hex"]);stdin=bytes.fromhex(fx["stdin_hex"])
    require(sha(raw)==fx["raw_sha256"] and sha(stdin)==fx["stdin_sha256"],"fixture bytes changed")
    req=read(root/"request.json")
    import win_non_killing,detached_owner
    expected={"schema":SCHEMA,"scope":"HISTORICAL_TSV9_FIXTURE_ONLY","native_dispatch":False,
      "nonce":req["nonce"],"owner_sha256":digest(SELF),
      "backend_sha256":digest(win_non_killing.__file__),"helper_sha256":digest(detached_owner.__file__),
      "runtime_sha256":digest(sys.executable),"raw_sha256":sha(raw),"stdin_sha256":sha(stdin),
      "raw_bytes":len(raw),"argv":argv_for(fx)}
    require(set(req)==set(expected) and req==expected,"fixture owner request not pinned")
    require(type(req["nonce"]) is str and len(req["nonce"])==32,"invalid nonce")
    return req,raw,stdin

def bind_identity(req,i):
    require(set(i)=={"pid","creation_filetime","nonce","request_sha256"} and
      type(i["pid"]) is int and i["pid"]>0 and type(i["creation_filetime"]) is int and i["creation_filetime"]>0 and
      i["nonce"]==req["nonce"] and i["request_sha256"]==sha(canonical(req)),"owner identity mismatch")
def verify_done(root,req,i,raw):
    work=root/"child";d=read(root/"DONE.json");r=read(work/"process.json");child=read(work/"identity.json")
    require(read(root/"owner.json")==i and read(root/"GO.json")==i,"owner/GO identity changed")
    require(set(d)=={"schema","request_sha256","owner","members","status","native_calls","whole_year_credit"} and
      d["schema"]==SCHEMA and d["request_sha256"]==sha(canonical(req)) and d["owner"]==i and d["status"]=="EXITED",
      "DONE envelope invalid")
    require(d["members"]=={n:digest(work/n) for n in MEMBERS},"DONE file digest mismatch")
    require(r["status"]=="EXITED" and r["exit_code"]==0 and r["argv"]==req["argv"] and
      r["native_admission"] is False and r["job_assigned_before_resume"] is True and
      r["cleanup_exit_confirmed"] is True and r["killed_for_slowness"] is False,"child lifecycle invalid")
    require(r["job_readback"]["active_limit"]==1 and r["job_readback"]["cpu_rate"]==500 and
      r["job_readback"]["process_commit_cap"]==1024**3 and r["job_readback"]["job_commit_cap"]==1024**3,
      "Windows Job Object limits not read back")
    require(read(work/"identity.json")["pid"]==r["pid"] and
      read(work/"identity.json")["creation_filetime"]==r["creation_filetime"],"child identity mismatch")
    require((work/"stdout.bin").read_bytes()==raw and (work/"stderr.bin").read_bytes()==b"",
      "historical TSV9 bytes not preserved")
    require(r["stdout_sha256"]==sha(raw) and r["stderr_sha256"]==sha(b""),"stream hashes mismatch")
    require(d["native_calls"]==d["whole_year_credit"]==0,"fixture received native credit")
    return {"status":"FINISHED_QA_REPLAY","owner":i,"child":child,"process":r,
      "native_date_calls":0,"whole_year_credit":0}

def worker(root):
    root=Path(root).resolve(strict=True);req,raw,stdin=pinned_request(root)
    pid=os.getpid();creation=process_creation(pid)
    require(creation is not None,"Windows owner process identity unavailable")
    i={"pid":pid,"creation_filetime":creation,"nonce":req["nonce"],"request_sha256":sha(canonical(req))}
    bind_identity(req,i);atomic_publish(root/"owner.json",i)
    until=time.monotonic()+20
    while not (root/"GO.json").is_file():
        if time.monotonic()>=until:
            atomic_publish(root/"blocked.json",{"status":"NO_DURABLE_GO","native_calls":0})
            return 12
        time.sleep(.05)
    require(read(root/"GO.json")==i,"GO does not bind exact owner")
    work=root/"child";work.mkdir(exist_ok=False)
    report=run_observed(req["argv"],work,stdin,completed_durations=[])
    require(pinned_request(root)[0]==req,"fixture request changed during child execution")
    require(report["status"]=="EXITED" and report["exit_code"]==0 and
      (work/"stdout.bin").read_bytes()==raw,"fixture child failed or changed raw bytes")
    atomic_publish(root/"DONE.json",{"schema":SCHEMA,"request_sha256":sha(canonical(req)),
      "owner":i,"members":{n:digest(work/n) for n in MEMBERS},"status":"EXITED",
      "native_calls":0,"whole_year_credit":0})
    return 0

def start(root):
    root=Path(root).resolve(strict=True);fx=read(root/"fixture.json")
    raw=bytes.fromhex(fx["raw_hex"]);stdin=bytes.fromhex(fx["stdin_hex"])
    require(sha(raw)==fx["raw_sha256"] and sha(stdin)==fx["stdin_sha256"],"fixture preflight failed")
    import win_non_killing,detached_owner
    req={"schema":SCHEMA,"scope":"HISTORICAL_TSV9_FIXTURE_ONLY","native_dispatch":False,
      "nonce":uuid.uuid4().hex,"owner_sha256":digest(SELF),"backend_sha256":digest(win_non_killing.__file__),
      "helper_sha256":digest(detached_owner.__file__),"runtime_sha256":digest(sys.executable),
      "raw_sha256":sha(raw),"stdin_sha256":sha(stdin),"raw_bytes":len(raw),"argv":argv_for(fx)}
    atomic_publish(root/"request.json",req)
    with (root/"owner-stdout.log").open("xb") as out,(root/"owner-stderr.log").open("xb") as err:
        proc=subprocess.Popen([sys.executable,"-B",str(SELF),"worker",str(root)],stdin=subprocess.DEVNULL,
          stdout=out,stderr=err,close_fds=True,
          creationflags=subprocess.DETACHED_PROCESS|subprocess.CREATE_NEW_PROCESS_GROUP)
    until=time.monotonic()+15
    while not (root/"owner.json").is_file():
        if proc.poll() is not None or time.monotonic()>=until:
            raise RuntimeError("detached owner handshake incomplete; no retry")
        time.sleep(.05)
    i=read(root/"owner.json");bind_identity(req,i)
    require(i["pid"]==proc.pid and process_creation(proc.pid)==i["creation_filetime"],
      "detached owner OS identity mismatch")
    atomic_publish(root/"GO.json",i)
    return i

def observe(root):
    root=Path(root).resolve(strict=True);req,raw,_=pinned_request(root)
    i=read(root/"owner.json");bind_identity(req,i);require(read(root/"GO.json")==i,"GO mismatch")
    actual=process_creation(i["pid"])
    if actual is not None:require(actual==i["creation_filetime"],"owner PID reused")
    if (root/"DONE.json").is_file():return verify_done(root,req,i,raw)
    if (root/"blocked.json").is_file():raise RuntimeError("owner blocked; preserve evidence")
    require(actual is not None,"owner absent without durable DONE; no relaunch")
    child_path=root/"child"/"identity.json";child=read(child_path) if child_path.is_file() else None
    live=False
    if child is not None:
        child_actual=process_creation(child["pid"])
        if child_actual is not None:
            require(child_actual==child["creation_filetime"],"child PID reused");live=True
    return {"status":"LIVE_OWNER_ADOPTED","owner":i,"child":child,"child_live":live,
      "new_processes":0,"native_date_calls":0,"whole_year_credit":0}

if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="worker":raise SystemExit(worker(Path(sys.argv[2]).resolve(strict=True)))
    raise SystemExit("fixture module has no native launch interface")
