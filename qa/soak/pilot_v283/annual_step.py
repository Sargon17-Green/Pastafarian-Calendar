"""Baseline-first integration with the existing v2 CrashStore.
No command-line launch and no admission override. Actual native step remains
unreachable under Issue 29 hold. Tests use a separate QA store and fixtures.
"""
import os,math,hashlib,json
from pathlib import Path
from evidence_gate import (source_lock,load_archive,canonical,sha,strict_json,require,
    transport_gate,one_line,PY_COMMIT,KT_COMMIT,PY_SHA,KT_CLOSURE,JAR_SHA,C,YEAR,
    YEAR_FIRST,YEAR_LAST,BOUNDARY_SHA)
from native_raw_pair_gate_v018 import verify_pair
from original_bounded_chunk_gate_v050 import kotlin_original_row,json_line
from native_execution_receipt_v038 import make_receipt
from recovery_store import CrashStore,validate_plan
from source_identity_gate_v036 import PROVENANCE_CONTRACT,IDENTITY_SCHEMA
from native_plan import commands,require_native_admission
from year_validator import robust_slow_threshold
SCHEMA="SOAK_V283_ANNUAL_STEP/1"
MODEL_SHA="b96870f4c48c4a58f42e1c4a18e4fce2b21b7509c461bc60720f1f09accd2199"
def make_plan(lock,cats,python_hash):
    def engine(id,alg,cls,source,binary,name_map,commit,path,entry):
        return {"id":id,"algorithm_id":alg,"source_sha256":source,"binary_sha256":binary,
          "name_map_sha256":name_map,"provenance":{"schema":IDENTITY_SCHEMA,
          "source_class":cls,"source_commit":commit,"repository":"Sargon17-Green/Pastafarian-Calendar",
          "source_path":path,"source_family":alg,"native_entrypoint":entry,
          "execution_method":"unchanged_reference_Fct" if cls=="reference" else "unchanged_original_Fct",
          "derived_from":None,"original_source_sha256":source}}
    require(lock["native_admission"] is False and lock["python_source_sha256"]==PY_SHA and
      lock["kotlin_closure_sha256"]==KT_CLOSURE and lock["jar_sha256"]==JAR_SHA and
      lock["catalog_sha256"]==sha(canonical(cats)),"source lock mismatch")
    pycat={k:[x["python_catalog"] for x in cats[k]] for k in ("cutlets","months")}
    ktcat={k:[x["kotlin_catalog"] for x in cats[k]] for k in ("cutlets","months")}
    plan={"contract":PROVENANCE_CONTRACT,"identity_contract":IDENTITY_SCHEMA,
      "soak_purpose":"EXPERIMENTAL_NATIVE_DIFFERENTIAL_UNCERTIFIED","independence_audit_status":"NOT_CERTIFIED",
      "calculation_day":C,"chunk_days":1,"years":[{"year":YEAR,"first_target_day":str(YEAR_FIRST),
      "last_target_day":str(YEAR_LAST),"boundary_evidence_sha256":MODEL_SHA}],"engines":[
      engine("REF-41","Python-Turkce-REF41","reference",PY_SHA,python_hash,sha(canonical(pycat)),
             PY_COMMIT,"tests/normative_reference.py","NormativeCalendar.calendar_date_ids"),
      engine("PROD-KT-CY","Kotlin-Cymraeg-PROD","original",KT_CLOSURE,JAR_SHA,
             sha(canonical({"catalog":ktcat,"stdout":"INDEX_ONLY"})),KT_COMMIT,
             "soak/Post55ProductionDateBridge.kt","Post55ProductionDateBridge.convert")]}
    validate_plan(plan);return plan
def command_for(t,engine,python,java,adapter,sources,jar,pywork,ktwork):
    p=commands(t,python,java,adapter,sources,jar,pywork,ktwork)[engine]
    if engine=="PROD-KT-CY":
        # Explicit output protocol, not a rewrite of native bytes.
        p["argv"].insert(1,"-Dline.separator=\n")
    return p
def process_gate_v282(report,argv,stdin,stdout,stderr,runtime_sha,history):
    require(report.get("schema")=="SOAK_V282_WINDOWS_PROCESS/1","wrong process schema")
    require(report.get("argv")==argv and report.get("stdin_sha256")==sha(stdin),"command or stdin mismatch")
    require(report.get("exe_sha256_before")==report.get("exe_sha256_after")==runtime_sha,"runtime changed")
    require(report.get("status")=="EXITED" and type(report.get("exit_code")) is int and report["exit_code"]==0,"unsuccessful process")
    require(all(report.get(k) is True for k in ("job_assigned_before_resume","resumed","cleanup_exit_confirmed")),"incomplete process lifecycle")
    require(all(type(report.get(k)) is int and report[k]>0 for k in ("pid","creation_filetime")),"missing process identity")
    require(report.get("wall_limit_seconds")==None and report.get("killed_for_slowness") is False,"elapsed cancellation forbidden")
    h=list(history)[-40:]
    require(report.get("comparable_history_count")==len(h) and report.get("slow_threshold_seconds")==robust_slow_threshold(h),"slowness threshold mismatch")
    require(type(report.get("slow_in_flight")) is bool and type(report.get("elapsed_seconds")) in (int,float)
      and math.isfinite(report["elapsed_seconds"]) and report["elapsed_seconds"]>=0,"invalid duration")
    j=report.get("job_readback",{})
    require(j.get("flags",0)&0x2308==0x2308 and j.get("active_limit")==1 and j.get("cpu_rate")==report.get("cpu_rate")==500,"job readback mismatch")
    require(j.get("job_commit_cap")==j.get("process_commit_cap")==report.get("memory_bytes")==1024**3,"memory cap mismatch")
    require(report.get("available_ram_at_launch_bytes",0)>=2*1024**3 and report.get("free_disk_at_launch_bytes",0)>=10*1024**3,"launch resources insufficient")
    require(report.get("output_poll_limit_bytes")==1024**2 and len(stdout)+len(stderr)<=1024**2,"output limit mismatch")
    for k,b in (("stdout",stdout),("stderr",stderr)):
        require(report.get(k+"_bytes")==len(b) and report.get(k+"_sha256")==sha(b),"process stream mismatch "+k)
    require(not stderr,"stderr not empty")
def decode(engine,t,raw,norm,transport,cats):
    require(one_line(raw)[1]=="LF","original stdout must use LF; preserve and stop otherwise")
    if engine=="REF-41":
        require(one_line(norm)[1]=="LF","normalized framing")
        transport_gate(t,raw,norm,transport)
        cm,mm=({x["python_catalog"]:x["index"] for x in cats[k]} for k in ("cutlets","months"))
        row=verify_pair(engine,raw,norm,cm,mm,C,str(t))
        require(row["year"]==YEAR and 1<=row["cutlet_index"]<=17 and 1<=row["month_index"]<=47,"Python year/index invalid")
        return norm
    require(engine=="PROD-KT-CY" and norm is None and transport is None,"unexpected Kotlin payload")
    return json_line(kotlin_original_row(raw,C,str(t),YEAR))
def commit_checked(store,chunk,raw,norm):
    # The preceding transport gate verifies semantics, v038 binds exact raw bytes.
    receipt=make_receipt(store.plan,store.plan_sha,chunk.engine_id,chunk.year,
        chunk.first_day,chunk.last_day,chunk.ordinal,norm,raw)
    return store.commit_chunk(chunk.engine_id,chunk.year,chunk.ordinal,norm,raw_stdout=raw,native_receipt=receipt)
def freeze_invalid(store,chunk,work,error):
    store.db.execute("BEGIN IMMEDIATE")
    try:
        store._record_incident("INVALID_NATIVE_EVIDENCE",{"schema":SCHEMA,"chunk":chunk.__dict__,
            "attempt_path":str(work),"error":type(error).__name__+": "+str(error)[:1000]})
        store.db.execute("COMMIT")
    except BaseException:
        store.db.execute("ROLLBACK");raise
def run_next(*,root,archive,pyroot,ktroot,adapter,jar,python,java,runtime_hashes):
    """One ordered source call. Admission intentionally hard disabled.
    Future release also requires detached owner, complete runtime closure and
    restart validation of all process receipts; this function is not ready to enable.
    """
    require_native_admission() # before imports, filesystem writes or process launch
    from win_non_killing import run_observed,digest,write_json
    root=Path(root).resolve();archive=Path(archive).resolve()
    lock=source_lock(archive,pyroot,ktroot,adapter,jar)
    _,cats,_=load_archive(archive)
    require(digest(python)==runtime_hashes["REF-41"] and digest(java)==runtime_hashes["PROD-KT-CY"],"runtime hashes changed")
    plan=make_plan(lock,cats,runtime_hashes["REF-41"])
    with CrashStore(root/"annual",plan) as store:
        # Existing store preserves complete baseline-first ordering and first mismatch.
        store.verify_and_recover()
        jobs=store.pending_jobs()
        if not jobs:return store.progress()
        chunk=jobs[0];t=int(chunk.first_day);engine=chunk.engine_id
        work=root/"attempts"/engine/str(chunk.ordinal)
        # A prior ambiguous attempt MUST NOT launch again. No blind restart.
        work.mkdir(parents=True,exist_ok=False)
        cmd=command_for(t,engine,python,java,adapter,pyroot,jar,work,work.with_name(work.name+"-unused")) if engine=="REF-41" else command_for(t,engine,python,java,adapter,pyroot,jar,work.with_name(work.name+"-unused"),work)
        write_json(work/"attempt.json",{"schema":SCHEMA,"plan_sha":store.plan_sha,
            "chunk":chunk.__dict__,"argv":cmd["argv"],"stdin_sha":sha(cmd["stdin"]),"source_lock":lock,
            "runtime_hashes":runtime_hashes})
        # No completed comparable history available at this integration stage.
        history=[]
        env_before=os.environ.get("PASTAFARI_SOAK_RESOURCE_ADMITTED")
        try:
            if engine=="REF-41":os.environ["PASTAFARI_SOAK_RESOURCE_ADMITTED"]="1"
            report=run_observed(cmd["argv"],work,cmd["stdin"],completed_durations=history)
            stdout=(work/"stdout.bin").read_bytes();stderr=(work/"stderr.bin").read_bytes()
            process_gate_v282(report,cmd["argv"],cmd["stdin"],stdout,stderr,runtime_hashes[engine],history)
            require(source_lock(archive,pyroot,ktroot,adapter,jar)==lock,"sources changed during computation")
            raw=(work/"native-raw.jsonl").read_bytes() if engine=="REF-41" else stdout
            norm=(work/"native-normalized.jsonl").read_bytes() if engine=="REF-41" else None
            tr=strict_json((work/"transport-receipt.json").read_bytes()) if engine=="REF-41" else None
            norm=decode(engine,t,raw,norm,tr,cats)
            write_json(work/"validated.json",{"schema":SCHEMA,"raw_sha":sha(raw),"normalized_sha":sha(norm),
                       "process_receipt_sha":sha((work/"process.json").read_bytes()),"plan_sha":store.plan_sha})
            commit_checked(store,chunk,raw,norm)
        except Exception as e:
            freeze_invalid(store,chunk,work,e);raise
        finally:
            if env_before is None:os.environ.pop("PASTAFARI_SOAK_RESOURCE_ADMITTED",None)
            else:os.environ["PASTAFARI_SOAK_RESOURCE_ADMITTED"]=env_before
        return store.progress()
