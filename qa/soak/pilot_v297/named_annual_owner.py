"""Annual detached owner integration, disabled by incident hold at BOTH entrypoints.
No native authorization override. No fixture promotion. The recovery functions
bind actual owner and process evidence before committing original raw bytes.
"""
from pathlib import Path
import hashlib,json,math,os,re,sys,time,uuid,subprocess
from named_annual_step import (SCHEMA,make_plan,source_lock,load_archive,canonical,sha,require,
    YEAR,CrashStore,decode,freeze_invalid)
from named_attempt_recovery import audit_year,audit_attempt,expected_command,read_bytes,j
from native_execution_receipt_v038 import make_receipt
from native_plan import require_native_admission
VERSION="SOAK_V297_NAMED_ANNUAL_OWNER/1"
SELF=Path(__file__).resolve()
FILES=("stdin.bin","identity.json","process.json","stdout.bin","stderr.bin")
def members(engine,slow):
    return FILES+(("slow.json",) if slow else ())+(("native-raw.jsonl","native-normalized.jsonl","transport-receipt.json") if engine=="REF-41" else ())
def file_sha(p):return sha(read_bytes(p))
def check_hash(s):return isinstance(s,str) and re.fullmatch("[a-f0-9]{64}",s) is not None
def history_checked(values):
    require(type(values) is list and len(values)<=40 and all(type(x) in (int,float) and math.isfinite(x) and x>=0 for x in values),"invalid history")
    return values
def build_request(store,chunk,work,lock,paths,hashes,closures,history,nonce,code_hashes):
    history_checked(history)
    require(set(hashes)==set(closures)=={"REF-41","PROD-KT-CY"} and all(check_hash(x) for x in (*hashes.values(),*closures.values())),"runtime pins missing")
    require(type(nonce) is str and re.fullmatch("[a-f0-9]{32}",nonce) is not None,"invalid nonce")
    require(set(code_hashes)=={"owner","backend","audit","step","runtime_probe","transport_source","renderer_source"} and all(check_hash(x) for x in code_hashes.values()),"code pins missing")
    cmd=expected_command(chunk,work,paths)
    return {"schema":VERSION,"scope":"NATIVE_DISABLED","nonce":nonce,"plan_sha":store.plan_sha,
       "chunk":chunk.__dict__,"source_lock":lock,"runtime_hashes":hashes,"runtime_closures":closures,
       "paths":{k:str(Path(v).resolve()) for k,v in sorted(paths.items())},
       "argv":cmd["argv"],"stdin_sha":sha(cmd["stdin"]),"history_mode":"RECENT40","history":history,
       "code_hashes":code_hashes}
def bind_identity(req,i):
    require(set(i)=={"pid","creation_filetime","nonce","request_sha256"} and
      i["nonce"]==req["nonce"] and i["request_sha256"]==sha(canonical(req)) and
      all(type(i[k]) is int and i[k]>0 for k in ("pid","creation_filetime")),"invalid owner identity")
def verify_done(req,work):
    i=j(work/"owner.json");bind_identity(req,i);require(j(work/"GO.json")==i,"GO identity mismatch")
    d=j(work/"DONE.json");r=j(work/"process.json")
    require(set(d)=={"schema","request_sha256","owner","members","status"} and d["schema"]==VERSION and
      d["request_sha256"]==sha(canonical(req)) and d["owner"]==i and d["status"]==r["status"]=="EXITED","DONE binding or status mismatch")
    names=members(req["chunk"]["engine_id"],r["slow_in_flight"])
    require(d["members"]=={n:file_sha(work/n) for n in names},"DONE member digest mismatch")
    return d
def current_code_hashes():
    import named_annual_step,named_attempt_recovery
    backend=SELF.parent.parent/"pilot_v282"/"win_non_killing.py"
    runtime_probe=SELF.parent.parent/"pilot_v287"/"runtime_probe.py"
    transport_source=SELF.parent.parent/"pilot_v296"/"NamedDateTransport.java"
    renderer_source=SELF.parent.parent/"pilot_v295"/"NativeCatalogDateRenderer.kt"
    return {k:sha(Path(m).read_bytes()) for k,m in (("owner",SELF),("backend",backend),
       ("audit",named_attempt_recovery.__file__),("step",named_annual_step.__file__),
       ("runtime_probe",runtime_probe),("transport_source",transport_source),
       ("renderer_source",renderer_source))}
def inspect_environment(paths,hashes,closures):
    from runtime_probe import inventory,digest
    require(set(paths)=={"archive","pyroot","ktroot","adapter","jar","python","java","python_home","java_home",
        "transport_jar","renderer_jar","transport_source","renderer_source"},"invalid environment paths")
    require(all(Path(v).is_absolute() for v in paths.values()),"absolute paths required")
    lock=source_lock(*(paths[k] for k in ("archive","pyroot","ktroot","adapter","jar")))
    for e,exe,root in (("REF-41","python","python_home"),("PROD-KT-CY","java","java_home")):
        x=Path(paths[exe]).resolve(strict=True);home=Path(paths[root]).resolve(strict=True)
        require(x.is_relative_to(home) and digest(x)==hashes[e],"runtime executable changed")
        require(inventory(home,python_alias=(e=="REF-41"))["sha256"]==closures[e],"runtime closure changed")
    pins={"transport_jar":"53a316bae0aeb6090f2fb37a40deb2560de8953110ce326a944f1ebc65713873",
          "renderer_jar":"557206029815c5721277cbb7adde3d2aa94a793f13fcbc8c9a8c91f9fde301b3",
          "transport_source":"169400da900a043c8fa17ecee3fd32464b6d28f24dfd51b814851303e7093b0f",
          "renderer_source":"738ab8f15718f4b498a734a3a2191f04cd3a42557acc47a4c4e59b4cb5617297"}
    for key,expected in pins.items():
        p=Path(paths[key])
        require(p.is_file() and not p.is_symlink() and sha(p.read_bytes())==expected,
                "named transport artifact/source changed: "+key)
    _,cats,_=load_archive(paths["archive"])
    return lock,cats
def publish(path,o):
    # Windows no-overwrite publication, including crash-left .part refusal.
    from detached_owner import publish as atomic
    atomic(path,o)
def native_worker(work):
    require_native_admission()  # before reading request or any child/process launch
    from detached_owner import process_creation
    from win_non_killing import run_observed
    work=Path(work).resolve(strict=True);req=j(work/"request.json")
    require(req["schema"]==VERSION and req["scope"]=="NATIVE_DISABLED","request scope changed")
    paths=req["paths"];hashes=req["runtime_hashes"];closures=req["runtime_closures"]
    lock,cats=inspect_environment(paths,hashes,closures)
    require(lock==req["source_lock"] and current_code_hashes()==req["code_hashes"],"owner source/code changed")
    from recovery_store import Chunk,canonical_bytes
    plan=make_plan(lock,cats,hashes["REF-41"]);plan_sha=sha(canonical_bytes(plan))
    chunk=Chunk(**req["chunk"])
    require(chunk.engine_id in ("REF-41","PROD-KT-CY") and chunk.year==YEAR and chunk.first_day==chunk.last_day and
      int(chunk.first_day)==int(plan["years"][0]["first_target_day"])+chunk.ordinal and
      0<=chunk.ordinal<4244 and req["plan_sha"]==plan_sha,"owner chunk not in exact year")
    require(work.name==str(chunk.ordinal) and work.parent.name==chunk.engine_id and work.parent.parent.name=="attempts","owner work path mismatch")
    cmd=expected_command(chunk,work,paths)
    require(req["argv"]==cmd["argv"] and req["stdin_sha"]==sha(cmd["stdin"]) and req["history_mode"]=="RECENT40","owner command/history policy changed")
    hist=history_checked(req["history"])
    manifest={"schema":SCHEMA,"plan_sha":plan_sha,"chunk":chunk.__dict__,"argv":cmd["argv"],
        "stdin_sha":sha(cmd["stdin"]),"source_lock":lock,"runtime_hashes":hashes}
    require(j(work/"attempt.json")==manifest,"attempt binding mismatch")
    i={"pid":os.getpid(),"creation_filetime":process_creation(os.getpid()),"nonce":req["nonce"],"request_sha256":sha(canonical(req))}
    bind_identity(req,i);publish(work/"owner.json",i)
    until=time.monotonic()+20
    while not (work/"GO.json").is_file():
        if time.monotonic()>=until:raise RuntimeError("no durable GO; never launch")
        time.sleep(.05)
    require(j(work/"GO.json")==i,"GO mismatch")
    if chunk.engine_id=="REF-41":os.environ["PASTAFARI_SOAK_RESOURCE_ADMITTED"]="1"
    else:os.environ.pop("PASTAFARI_SOAK_RESOURCE_ADMITTED",None)
    report=run_observed(cmd["argv"],work,cmd["stdin"],completed_durations=hist)
    require(inspect_environment(paths,hashes,closures)[0]==lock and current_code_hashes()==req["code_hashes"] and j(work/"request.json")==req,"owner postflight changed")
    require(report["status"]=="EXITED" and report["exit_code"]==0,"child failed; preserve evidence")
    publish(work/"DONE.json",{"schema":VERSION,"request_sha256":sha(canonical(req)),"owner":i,
        "members":{n:file_sha(work/n) for n in members(chunk.engine_id,report["slow_in_flight"])},"status":"EXITED"})
def checked_completed(store,chunk,work,req,lock,cats,paths,hashes,history):
    verify_done(req,work)
    v=audit_attempt(store,chunk,work,lock,cats,paths,hashes,history)
    return v
def commit_completed(store,chunk,work,req,lock,cats,paths,hashes,history):
    require_native_admission()
    v=checked_completed(store,chunk,work,req,lock,cats,paths,hashes,history)
    if v["status"]=="COMMITTED_REPLAY_MATCH":return v
    require(v["status"]=="COMPLETE_UNCOMMITTED_NO_RELAUNCH","unfinished attempt")
    e=chunk.engine_id;t=int(chunk.first_day)
    raw=read_bytes(work/"native-raw.jsonl",16384) if e=="REF-41" else read_bytes(work/"stdout.bin",16384)
    norm=read_bytes(work/"native-normalized.jsonl",16384) if e=="REF-41" else None
    tr=j(work/"transport-receipt.json") if e=="REF-41" else None
    norm=decode(e,t,raw,norm,tr,cats);expected=v["validated"]
    require(sha(raw)==expected["raw_sha"] and sha(norm)==expected["normalized_sha"] and file_sha(work/"process.json")==expected["process_receipt_sha"],"completion changed")
    target=work/"validated.json";stage=work/"validated.json.part"
    if target.exists():require(j(target)==expected and not stage.exists(),"validation publication ambiguous")
    else:
        data=canonical(expected)
        if stage.exists():require(read_bytes(stage)==data,"staged validation changed")
        else:store._durable_write(stage,data)
        os.replace(stage,target);store._sync_dir(work)
    receipt=make_receipt(store.plan,store.plan_sha,e,chunk.year,chunk.first_day,chunk.last_day,chunk.ordinal,norm,raw)
    store.commit_chunk(e,chunk.year,chunk.ordinal,norm,raw_stdout=raw,native_receipt=receipt)
    return checked_completed(store,chunk,work,req,lock,cats,paths,hashes,history)
def controller_step(root,paths,hashes,closures):
    require_native_admission()  # before even creating a ledger
    from detached_owner import process_creation
    root=Path(root).resolve(strict=True);lock,cats=inspect_environment(paths,hashes,closures)
    paths={k:str(Path(v).resolve()) for k,v in paths.items()};code=current_code_hashes()
    plan=make_plan(lock,cats,hashes["REF-41"])
    with CrashStore(root/"annual",plan) as store:
        # Explicitly avoid automatic orphan import prior to independent process audit.
        # Recheck every committed record, owner request and history in order.
        histories={e:[] for e in store.engines};pending=None;gap=False
        for e in store.engines:
            for chunk in store.expected_chunks(e,YEAR):
                work=root/"attempts"/e/str(chunk.ordinal);reg=store._chunk_registered(chunk)
                if not work.exists():
                    require(reg is None,"committed chunk has no attempt");gap=True
                    continue
                require(not gap and pending is None,"attempt after gap or pending attempt")
                require(work.is_dir() and not work.is_symlink(),"unsafe attempt")
                if not (work/"request.json").is_file():
                    require(reg is None,"committed attempt missing request")
                    return {"status":"AMBIGUOUS_ATTEMPT_NO_RELAUNCH"}
                req=j(work/"request.json");hist=histories[e][-40:]
                expected=build_request(store,chunk,work,lock,paths,hashes,closures,hist,req["nonce"],code)
                require(req==expected,"owner request changed")
                if reg is None:
                    pending=(chunk,work,req,hist);continue
                v=checked_completed(store,chunk,work,req,lock,cats,paths,hashes,hist)
                require(v["status"]=="COMMITTED_REPLAY_MATCH","invalid committed attempt")
                histories[e].append(v["elapsed"])
        if store.incident() is not None:return {"status":"INCIDENT_HALTED","incident":store.incident()}
        if pending:
            chunk,work,req,hist=pending
            if (work/"DONE.json").is_file():
                try:return commit_completed(store,chunk,work,req,lock,cats,paths,hashes,hist)
                except Exception as ex:freeze_invalid(store,chunk,work,ex);raise
            if not (work/"owner.json").is_file() or not (work/"GO.json").is_file():
                return {"status":"AMBIGUOUS_HANDSHAKE_NO_RELAUNCH"}
            i=j(work/"owner.json");bind_identity(req,i);require(j(work/"GO.json")==i,"GO mismatch")
            observed=process_creation(i["pid"])
            if observed!=i["creation_filetime"]:return {"status":"OWNER_NOT_VERIFIED_NO_RELAUNCH"}
            child=None
            if (work/"identity.json").is_file():
                child=j(work/"identity.json");actual=process_creation(child["pid"])
                require(actual is None or actual==child["creation_filetime"],"child PID reused")
            return {"status":"LIVE_OWNER_ADOPTED","owner":i,"child":child,"new_processes":0}
        jobs=store.pending_jobs()
        if not jobs:return {"status":"YEAR_LEDGER_COMPLETE_NOT_OFFICIALLY_ADMITTED"}
        chunk=jobs[0];work=root/"attempts"/chunk.engine_id/str(chunk.ordinal);work.mkdir(parents=True,exist_ok=False)
        req=build_request(store,chunk,work,lock,paths,hashes,closures,histories[chunk.engine_id][-40:],uuid.uuid4().hex,code)
        publish(work/"attempt.json",{"schema":SCHEMA,"plan_sha":store.plan_sha,"chunk":chunk.__dict__,"argv":req["argv"],
            "stdin_sha":req["stdin_sha"],"source_lock":lock,"runtime_hashes":hashes})
        publish(work/"request.json",req)
        with (work/"owner-stdout.log").open("xb") as out,(work/"owner-stderr.log").open("xb") as err:
            proc=subprocess.Popen([sys.executable,"-B",str(SELF),"worker",str(work)],stdin=subprocess.DEVNULL,stdout=out,stderr=err,
               close_fds=True,creationflags=subprocess.DETACHED_PROCESS|subprocess.CREATE_NEW_PROCESS_GROUP)
        until=time.monotonic()+15
        while not (work/"owner.json").is_file():
            if proc.poll() is not None or time.monotonic()>=until:return {"status":"OWNER_HANDSHAKE_INCOMPLETE_NO_RELAUNCH"}
            time.sleep(.05)
        i=j(work/"owner.json");bind_identity(req,i)
        require(i["pid"]==proc.pid and process_creation(proc.pid)==i["creation_filetime"],"owner identity mismatch")
        publish(work/"GO.json",i)
        return {"status":"OWNER_STARTED","owner":i}
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="worker":native_worker(Path(sys.argv[2]))
    else:raise SystemExit("Native dispatch disabled")
