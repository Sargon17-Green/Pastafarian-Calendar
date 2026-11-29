"""Windows detached owner for the real Kotlin catalog renderer; no date F call."""
from pathlib import Path
import hashlib,json,os,sys,time,uuid,subprocess
from win_non_killing import run_observed,digest
from detached_owner import process_creation,publish as atomic_publish
SCHEMA="SOAK_V299_WINDOWS_KOTLIN_RENDERER_OWNER/1"
SELF=Path(__file__).resolve()
MEMBERS=("stdin.bin","identity.json","process.json","stdout.bin","stderr.bin")
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")
def read(p):return json.loads(Path(p).read_bytes())
def require(ok,msg):
    if not ok:raise ValueError(msg)
def fixture_data(root):
    fx=read(root/"fixture.json")
    keys={"stdin_hex","expected_hex","stdin_sha256","expected_sha256","java_exe","renderer_jar",
      "original_jar","wrapper_classes","wrapper_class_sha256","renderer_source","renderer_source_sha256",
      "wrapper_source","wrapper_source_sha256","argv"}
    require(set(fx)==keys,"fixture fields changed")
    stdin=bytes.fromhex(fx["stdin_hex"]);expected=bytes.fromhex(fx["expected_hex"])
    require(sha(stdin)==fx["stdin_sha256"] and sha(expected)==fx["expected_sha256"],"fixture byte hash mismatch")
    java=Path(fx["java_exe"]).resolve(strict=True)
    renderer=Path(fx["renderer_jar"]).resolve(strict=True)
    original=Path(fx["original_jar"]).resolve(strict=True)
    classes=Path(fx["wrapper_classes"]).resolve(strict=True)
    rsource=Path(fx["renderer_source"]).resolve(strict=True)
    wsource=Path(fx["wrapper_source"]).resolve(strict=True)
    cls=classes/"pastafari"/"DelayedNativeCatalogReplay.class"
    require(java.is_file() and renderer.is_file() and original.is_file() and cls.is_file(),"fixture executable missing")
    require(sha(renderer.read_bytes())=="557206029815c5721277cbb7adde3d2aa94a793f13fcbc8c9a8c91f9fde301b3","v295 renderer artifact changed")
    require(sha(original.read_bytes())=="70f2567a67712511f7e86c8ed3147c26c373f33150f7d707f390c207c9c522d6","archived original JAR changed")
    require(sha(rsource.read_bytes())=="738ab8f15718f4b498a734a3a2191f04cd3a42557acc47a4c4e59b4cb5617297","Kotlin renderer source changed")
    require(sha(cls.read_bytes())==fx["wrapper_class_sha256"] and sha(wsource.read_bytes())==fx["wrapper_source_sha256"],"fixture wrapper source/bytecode changed")
    argv=[str(java),"-Xmx128m","-XX:ActiveProcessorCount=2","-cp",os.pathsep.join((str(classes),str(renderer),str(original))),"pastafari.DelayedNativeCatalogReplay"]
    require(fx["argv"]==argv,"Java renderer argv changed")
    require(stdin.count(b"\n")==2 and stdin.endswith(b"\n") and expected.count(b"\n")==2 and expected.endswith(b"\n"),"expected exactly two LF rows")
    require(b"\r" not in stdin+expected,"CRLF fixture forbidden")
    return fx,stdin,expected,java,renderer,original,cls,wsource,rsource
def request_payload(root,nonce):
    fx,stdin,expected,java,renderer,original,cls,wsource,rsource=fixture_data(root)
    import win_non_killing,detached_owner
    return {"schema":SCHEMA,"scope":"ARCHIVED_KOTLIN_CATALOG_REPLAY_ONLY","native_dispatch":False,
      "nonce":nonce,"owner_sha256":digest(SELF),"backend_sha256":digest(win_non_killing.__file__),
      "helper_sha256":digest(detached_owner.__file__),"python_sha256":digest(sys.executable),
      "java_sha256":sha(java.read_bytes()),"renderer_sha256":sha(renderer.read_bytes()),
      "original_jar_sha256":sha(original.read_bytes()),"wrapper_class_sha256":sha(cls.read_bytes()),
      "renderer_source_sha256":sha(rsource.read_bytes()),"wrapper_source_sha256":sha(wsource.read_bytes()),
      "fixture_sha256":sha(canonical(fx)),"stdin_sha256":sha(stdin),"expected_sha256":sha(expected),
      "stdin_bytes":len(stdin),"expected_bytes":len(expected),"argv":fx["argv"]}
def pinned_request(root):
    req=read(root/"request.json")
    require(type(req.get("nonce")) is str and len(req["nonce"])==32,"invalid nonce")
    require(req==request_payload(root,req["nonce"]),"owner request or executable pins changed")
    return req,fixture_data(root)[1:3]
def bind_identity(req,i):
    require(set(i)=={"pid","creation_filetime","nonce","request_sha256"} and
      type(i["pid"]) is int and i["pid"]>0 and type(i["creation_filetime"]) is int and i["creation_filetime"]>0 and
      i["nonce"]==req["nonce"] and i["request_sha256"]==sha(canonical(req)),"owner identity mismatch")
def verify_done(root,req,i,stdin,expected):
    work=root/"child";d=read(root/"DONE.json");r=read(work/"process.json");ci=read(work/"identity.json")
    require(read(root/"owner.json")==i and read(root/"GO.json")==i,"owner/GO identity changed")
    require(set(d)=={"schema","request_sha256","owner","members","status","native_date_calls","whole_year_credit"} and
      d["schema"]==SCHEMA and d["request_sha256"]==sha(canonical(req)) and d["owner"]==i and
      d["status"]=="EXITED" and d["native_date_calls"]==0 and d["whole_year_credit"]==0,"DONE envelope invalid")
    require(d["members"]=={n:digest(work/n) for n in MEMBERS},"DONE file digest mismatch")
    require(r["status"]=="EXITED" and r["exit_code"]==0 and r["argv"]==req["argv"] and
      r["native_admission"] is False and r["job_assigned_before_resume"] is True and
      r["cleanup_exit_confirmed"] is True and r["resumed"] is True and r["killed_for_slowness"] is False and
      r["slow_in_flight"] is False,"Java child lifecycle invalid")
    require(ci["pid"]==r["pid"] and ci["creation_filetime"]==r["creation_filetime"] and
      ci["native_admission"] is False,"Java child identity mismatch")
    jr=r["job_readback"]
    require(jr["active_limit"]==1 and jr["cpu_rate"]==500 and
      jr["process_commit_cap"]==1024**3 and jr["job_commit_cap"]==1024**3,"Windows Job Object limits not read back")
    require(type(r["peak_job_commit_bytes"]) is int and 0<=r["peak_job_commit_bytes"]<=1024**3 and
      type(r["peak_process_commit_bytes"]) is int and 0<=r["peak_process_commit_bytes"]<=1024**3,"measured commit peak invalid")
    require(r["available_ram_at_launch_bytes"]>=2*1024**3 and r["free_disk_at_launch_bytes"]>=10*1024**3,
      "Windows resource admission receipt invalid")
    require(r["exe_sha256_before"]==req["java_sha256"]==r["exe_sha256_after"],"Java executable changed")
    require((work/"stdin.bin").read_bytes()==stdin and (work/"stdout.bin").read_bytes()==expected and
      (work/"stderr.bin").read_bytes()==b"","Kotlin renderer raw bytes differ")
    require(r["stdin_sha256"]==sha(stdin) and r["stdout_sha256"]==sha(expected) and
      r["stderr_sha256"]==sha(b""),"Java stream digest mismatch")
    return {"status":"FINISHED_WINDOWS_KOTLIN_RENDERER_REPLAY","owner":i,"child":ci,"process":r,
      "native_date_calls":0,"whole_year_credit":0}
def worker(root):
    root=Path(root).resolve(strict=True);req,(stdin,expected)=pinned_request(root)
    pid=os.getpid();creation=process_creation(pid)
    require(creation is not None,"Windows owner process identity unavailable")
    i={"pid":pid,"creation_filetime":creation,"nonce":req["nonce"],"request_sha256":sha(canonical(req))}
    bind_identity(req,i);atomic_publish(root/"owner.json",i)
    until=time.monotonic()+20
    while not (root/"GO.json").is_file():
        if time.monotonic()>=until:
            atomic_publish(root/"blocked.json",{"status":"NO_DURABLE_GO","native_date_calls":0})
            return 12
        time.sleep(.05)
    require(read(root/"GO.json")==i,"GO does not bind exact owner")
    work=root/"child";work.mkdir(exist_ok=False)
    report=run_observed(req["argv"],work,stdin,completed_durations=[])
    require(pinned_request(root)[0]==req,"fixture or source changed during child execution")
    require(report["status"]=="EXITED" and report["exit_code"]==0 and
      (work/"stdout.bin").read_bytes()==expected and (work/"stderr.bin").read_bytes()==b"",
      "Kotlin renderer process failed or changed raw bytes")
    atomic_publish(root/"DONE.json",{"schema":SCHEMA,"request_sha256":sha(canonical(req)),
      "owner":i,"members":{n:digest(work/n) for n in MEMBERS},"status":"EXITED",
      "native_date_calls":0,"whole_year_credit":0})
    return 0
def start(root):
    root=Path(root).resolve(strict=True)
    state_names=("request.json","request.json.part","owner.json","owner.json.part","GO.json","GO.json.part",
      "DONE.json","DONE.json.part","blocked.json","blocked.json.part")
    require(not any((root/n).exists() for n in state_names),"attempt state already exists; no relaunch or staging residue")
    nonce=uuid.uuid4().hex
    req=request_payload(root,nonce);atomic_publish(root/"request.json",req)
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
    root=Path(root).resolve(strict=True);req,(stdin,expected)=pinned_request(root)
    i=read(root/"owner.json");bind_identity(req,i);require(read(root/"GO.json")==i,"GO mismatch")
    actual=process_creation(i["pid"])
    if actual is not None:require(actual==i["creation_filetime"],"owner PID reused")
    if (root/"DONE.json").is_file():return verify_done(root,req,i,stdin,expected)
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
