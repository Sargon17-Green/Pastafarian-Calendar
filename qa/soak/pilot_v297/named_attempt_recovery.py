"""Recovery audit for v283's actual attempt format. Read-only: no launch or commit.
Detached native owner integration still required. Audit never credits fixture data.
The caller must use the existing CrashStore exclusive supervisor lock.
"""
from pathlib import Path
from named_annual_step import (SCHEMA,command_for,decode,process_gate_v282,make_plan,
    source_lock,load_archive,canonical,sha,strict_json,require,YEAR)
from native_plan import require_native_admission
import math
MAX_JSON=1024**2
def read_bytes(path,limit=MAX_JSON):
    path=Path(path)
    require(path.is_file() and not path.is_symlink(),"missing/unsafe evidence "+str(path))
    require(path.stat().st_size<=limit,"oversized evidence "+str(path))
    b=path.read_bytes();require(len(b)<=limit,"evidence grew during read")
    return b
def j(path):return strict_json(read_bytes(path))
def expected_command(chunk,work,paths):
    engine=chunk.engine_id
    other=work.with_name(work.name+"-unused")
    return command_for(int(chunk.first_day),engine,paths["python"],paths["java"],paths["adapter"],
        paths["pyroot"],paths["jar"],work if engine=="REF-41" else other,
        work if engine=="PROD-KT-CY" else other,paths["transport_jar"],paths["renderer_jar"])
def audit_attempt(store,chunk,work,lock,cats,paths,runtime_hashes,history):
    require(work.is_dir() and not work.is_symlink(),"attempt folder missing/unsafe")
    cmd=expected_command(chunk,work,paths)
    manifest={"schema":SCHEMA,"plan_sha":store.plan_sha,"chunk":chunk.__dict__,"argv":cmd["argv"],
        "stdin_sha":sha(cmd["stdin"]),"source_lock":lock,"runtime_hashes":runtime_hashes}
    require(j(work/"attempt.json")==manifest,"attempt manifest does not bind exact plan")
    require(read_bytes(work/"stdin.bin")==cmd["stdin"],"stdin bytes changed")
    # An unfinished directory is NEVER a reason to relaunch. Even missing identity
    # can mean a child was created before the identity write completed.
    if not (work/"process.json").is_file():
        return {"status":"UNRESOLVED_ATTEMPT_NO_RELAUNCH","identity":j(work/"identity.json") if (work/"identity.json").is_file() else None}
    rb=read_bytes(work/"process.json");r=strict_json(rb)
    i=j(work/"identity.json")
    expected_i={"schema":"SOAK_V282_SUSPENDED_IDENTITY/1","pid":r["pid"],"creation_filetime":r["creation_filetime"],
        "exe_sha256":runtime_hashes[chunk.engine_id],"stdin_sha256":sha(cmd["stdin"]),"argv":cmd["argv"],
        "job_readback":r["job_readback"],"native_admission":False}
    require(i==expected_i,"suspended identity changed")
    stdout=read_bytes(work/"stdout.bin");stderr=read_bytes(work/"stderr.bin")
    process_gate_v282(r,cmd["argv"],cmd["stdin"],stdout,stderr,runtime_hashes[chunk.engine_id],history)
    if r["slow_in_flight"]:
        s=j(work/"slow.json")
        require(s["status"]=="SLOW_IN_FLIGHT" and s["pid"]==r["pid"] and s["creation_filetime"]==r["creation_filetime"]
            and s["threshold_seconds"]==r["slow_threshold_seconds"] and s["new_processes"]==0 and s["killed_for_slowness"] is False
            and s["elapsed_seconds"]>=s["threshold_seconds"] and s["elapsed_seconds"]<=r["elapsed_seconds"],"slow receipt changed")
    else:require(not (work/"slow.json").exists(),"unexpected slow receipt")
    engine=chunk.engine_id;t=int(chunk.first_day)
    raw=read_bytes(work/"native-raw.jsonl",16384) if engine=="REF-41" else stdout
    norm=read_bytes(work/"native-normalized.jsonl",16384) if engine=="REF-41" else None
    tr=j(work/"transport-receipt.json") if engine=="REF-41" else None
    norm=decode(engine,t,raw,norm,tr,cats)
    expected_v={"schema":SCHEMA,"raw_sha":sha(raw),"normalized_sha":sha(norm),"process_receipt_sha":sha(rb),"plan_sha":store.plan_sha}
    if (work/"validated.json").exists():
        require(j(work/"validated.json")==expected_v,"validated receipt differs")
    registered=store._chunk_registered(chunk)
    if registered is None:
        return {"status":"COMPLETE_UNCOMMITTED_NO_RELAUNCH","validated":expected_v,"elapsed":r["elapsed_seconds"]}
    require((work/"validated.json").is_file(),"committed chunk lacks validated attempt receipt")
    require(registered==(sha(norm),len(norm)),"ledger registration differs from source")
    store._check_registered_file(chunk,registered)
    rp,_=store._native_receipt_paths(chunk)
    require(read_bytes(rp,16384)==raw and read_bytes(store._chunk_path(chunk),16384)==norm,"ledger bytes differ from attempt")
    return {"status":"COMMITTED_REPLAY_MATCH","elapsed":r["elapsed_seconds"]}
def audit_year(store,root,lock,cats,paths,runtime_hashes,*,history_mode="V283_EMPTY"):
    """Reconstruct order, exact per-engine completed history, and one unresolved attempt.
    V283 used empty history, so audit it as recorded. V285 history-aware launches
    need an explicit plan version; the two modes may never be silently mixed.
    """
    require(history_mode in ("V283_EMPTY","RECENT40"),"unknown history policy")
    require(len(store.years)==1 and list(store.engines)==["REF-41","PROD-KT-CY"],"unexpected year plan")
    require(store.plan["chunk_days"]==1,"unexpected chunk size")
    root=Path(root).resolve();history={e:[] for e in store.engines};unresolved=None;verified=0
    expected_dirs=set();gap=False
    for e in store.engines:
        for chunk in store.expected_chunks(e,YEAR):
            work=root/"attempts"/e/str(chunk.ordinal)
            registered=store._chunk_registered(chunk)
            if not work.exists():
                require(registered is None,"registered chunk lacks original process directory")
                gap=True;continue
            require(not gap and unresolved is None,"work exists after gap/unresolved attempt")
            expected_dirs.add(work)
            h=[] if history_mode=="V283_EMPTY" else history[e][-40:]
            v=audit_attempt(store,chunk,work,lock,cats,paths,runtime_hashes,h)
            if v["status"]=="COMMITTED_REPLAY_MATCH":
                verified+=1;history[e].append(v["elapsed"])
            else:
                require(registered is None,"unresolved registered chunk")
                unresolved={"engine":e,"ordinal":chunk.ordinal,**v};gap=True
    a=root/"attempts"
    if a.exists():
        require(not a.is_symlink(),"unsafe attempts root")
        for e in a.iterdir():
            require(e.name in store.engines and e.is_dir() and not e.is_symlink(),"unexpected engine attempt folder")
            for work in e.iterdir():require(work in expected_dirs,"unexpected attempt path")
    return {"schema":"SOAK_V285_ATTEMPT_RECOVERY/1","verified_committed_attempts":verified,
        "completed_durations":{e:history[e][-40:] for e in history},"unresolved":unresolved,
        "incident":store.incident(),"native_date_calls":0,"whole_year_credit":0,
        "admitted_engines":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
def checked_recovery(store,root,archive,paths,runtime_hashes):
    """Future actual admission hook. Source/runtime recheck before auditing.
    This path never launches. Existing hold remains absolute.
    """
    lock=source_lock(archive,paths["pyroot"],paths["ktroot"],paths["adapter"],paths["jar"])
    _,cats,_=load_archive(archive)
    for e,k in (("REF-41","python"),("PROD-KT-CY","java")):
        require(sha(Path(paths[k]).read_bytes())==runtime_hashes[e],"runtime changed")
    require(store.plan==make_plan(lock,cats,runtime_hashes["REF-41"]),"full immutable plan mismatch")
    return audit_year(store,root,lock,cats,paths,runtime_hashes)
