"""Verified orphan completion recovery. No process launch, no native admission.
Only the exact miniature QA plan is writable in this version. Real native
recovery additionally needs a pinned detached owner DONE and runtime closure.
"""
from pathlib import Path
import os
from annual_step import (SCHEMA,canonical,sha,require,decode,commit_checked,make_plan,YEAR)
from attempt_recovery import audit_year,audit_attempt,read_bytes,j
from native_execution_receipt_v038 import make_receipt
from native_plan import require_native_admission
VERSION="SOAK_V288_ORPHAN_RECOVERY/1"
def recover_native(*args,**kwargs):
    require_native_admission()
    raise RuntimeError("native detached-owner receipt gate not implemented")
def recover_fixture(store,root,lock,cats,paths,runtime_hashes,*,crash=None):
    # No real annual store can enter the writable fixture path.
    require(runtime_hashes=={"REF-41":"a"*64,"PROD-KT-CY":"b"*64},"fixture runtime identity required")
    plan=make_plan(lock,cats,runtime_hashes["REF-41"])
    plan["years"][0].update(first_target_day="-15055672",last_target_day="-15055671")
    require(store.plan==plan,"only exact historical two-day QA plan is writable")
    require(store.root==Path(root).resolve()/"annual","fixture store path mismatch")
    state=audit_year(store,root,lock,cats,paths,runtime_hashes,history_mode="V283_EMPTY")
    def result(status):
        return {"schema":VERSION,"status":status,"native_date_calls":0,"whole_year_credit":0,
                "admitted_engines":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
    if state["incident"] is not None:return result("INCIDENT_HALTED")
    orphan=state["unresolved"]
    if orphan is None:return result("NOTHING_TO_RECOVER")
    if orphan["status"]!="COMPLETE_UNCOMMITTED_NO_RELAUNCH":return result("INCOMPLETE_NO_RELAUNCH")
    jobs=store.pending_jobs()
    require(bool(jobs),"unexpected empty pending queue")
    chunk=jobs[0];e=chunk.engine_id;t=int(chunk.first_day)
    require((e,chunk.ordinal)==(orphan["engine"],orphan["ordinal"]),"orphan is not next ordered chunk")
    work=Path(root).resolve()/"attempts"/e/str(chunk.ordinal)
    # Revalidate exact process and decoded bytes BEFORE restoring ledger state.
    check=audit_attempt(store,chunk,work,lock,cats,paths,runtime_hashes,[])
    require(check["status"]==orphan["status"] and check["validated"]==orphan["validated"],"orphan changed during recovery")
    raw=read_bytes(work/"native-raw.jsonl",16384) if e=="REF-41" else read_bytes(work/"stdout.bin",16384)
    norm=read_bytes(work/"native-normalized.jsonl",16384) if e=="REF-41" else None
    tr=j(work/"transport-receipt.json") if e=="REF-41" else None
    norm=decode(e,t,raw,norm,tr,cats)
    v=check["validated"]
    require(sha(raw)==v["raw_sha"] and sha(norm)==v["normalized_sha"] and sha(read_bytes(work/"process.json"))==v["process_receipt_sha"],"orphan payload changed")
    # Existing validated receipt uses JSON semantics, not a requirement on formatting.
    target=work/"validated.json";stage=work/"validated.json.part"
    if target.exists():
        require(j(target)==v and not stage.exists(),"ambiguous validated receipt")
    else:
        data=canonical(v)
        if stage.exists():require(read_bytes(stage)==data,"conflicting staged validation receipt")
        else:store._durable_write(stage,data)
        if crash=="after_validation_fsync":os._exit(81)
        os.replace(stage,target);store._sync_dir(work)
    if crash=="after_validation_publish":os._exit(82)
    # Existing store performs identical-byte replay of staged sidecars/payload
    # and compares candidate against the fully completed baseline atomically.
    receipt=make_receipt(store.plan,store.plan_sha,e,chunk.year,chunk.first_day,chunk.last_day,chunk.ordinal,norm,raw)
    store.commit_chunk(e,chunk.year,chunk.ordinal,norm,raw_stdout=raw,native_receipt=receipt,
                       inject_crash_at=crash if crash in ("after_payload_fsync","after_payload_publish","after_db_commit") else None)
    final=audit_year(store,root,lock,cats,paths,runtime_hashes,history_mode="V283_EMPTY")
    require(final["verified_committed_attempts"]==state["verified_committed_attempts"]+1,"recovery cardinality mismatch")
    return {**result("RECOVERED_FIXTURE_ONLY"),"engine":e,"ordinal":chunk.ordinal,
            "incident":final["incident"],"new_processes":0}
