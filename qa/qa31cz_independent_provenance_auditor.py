#!/usr/bin/env python3
"""QA31CZ independent Python 3 physical-provenance auditor; never runs Native."""
import argparse
import gzip
import hashlib
import json
import os
from collections import Counter
from pathlib import Path

import qa31cy_independent_telemetry_core as core

ACTIVE_PIN = "7418e1ec5fe88fe5c14b75710dea2d5607527f28"
HELPER_PIN = "bb626658309627704d0cdd2c162a1bdd16e1ad10"
INTERPRETER_ADAPTER = "qa/stage1_native_current_fork_route_differential.py"
INTERPRETER_ADAPTER_PIN = "3cedb2b0a35efac51dc53e75c2590d31fe538185"
AUDIT_HELPERS = {
    "qa/qa31cy_independent_telemetry_core.py":"896312cb0f6387d21bddc5c4b12b953a1b2c73ec",
    "qa/qa31cy_direct_successor.py":"c3fec8effb049a5fb0f52271410b56ae31f5e050",
    "qa/qa31cy_mode_successor.py":"a4128c67883fe9577ee94d60e03cd98b444b0558",
    "qa/qa31cy_conditional_operands.py":"c0eabc60d9f42debca9da15df06f217323dbb1a4",
    "qa/qa31cy_gate_receipt.py":"e83e4e76cbef6f47a602456094e45e9935bf8d56",
    "qa/qa31cy_scan_dispatch_oracle.py":"a28d95823574c0fa435f44b18003d8b9a8130246"
}
COUNT_REF_PIN = "f941efc793c9eee4accf5d03873f8ed029b16725"
SAVE_REF_PIN = "7b5e79aa6e2bfb636717cb018a3db6a13fb2bb44"
RUNTIME = "e72d8beec82082134a752c9e23f131092bf1fe9e0f39d2c20c9de25bfbcfd4ac"
EXPECTED_RESOURCE_LIMITS = {"cgroup_version":2,"cpu_max":"100000 100000",
    "memory_max":"1073741824","pids_max":"128","ipv4_default_routes":0,
    "ipv6_default_routes":0}
SCHEMA = "qa31cz-sixth-digit-provenance-v1"
ENTER, GATE, PLUS, MINUS, JOIN = (959,1050),(1020,1046),(1021,1046),(1020,1047),(961,1050)
INC, SUM = (43,1702),(53,1704)
EXPECTED_CASES = {
    "positive_healthy": {"fields":[0,909909,0,808808],"increments":[17,0,1700,17000,0,1700000],"mask":0},
    "positive_forced_mask33": {"fields":[0,909909,0,808808],"increments":[17,0,1700,17000,0,1700000],"mask":33},
    "negative_healthy": {"fields":[1,909909,1,808808],"increments":[-17,0,-1700,-17000,0,-1700000],"mask":0},
    "negative_forced_mask33": {"fields":[1,909909,1,808808],"increments":[-17,0,-1700,-17000,0,-1700000],"mask":33},
}

def need(ok, why):
    if not ok:
        raise ValueError(why)

def git_blob(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

def sha_file(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(1<<20),b""):
            h.update(chunk)
    return h.hexdigest()

def signed_fields(fields, shift):
    result=[]
    for flag,magnitude in (fields[:2],fields[2:]):
        value=(-magnitude if flag else magnitude)-shift
        result.extend((int(value<0),abs(value)))
    return result

def force_indices(mask):
    return [i for i in range(6) if mask & (1<<i)]

def top_stack(frames):
    need(isinstance(frames,list) and bool(frames),"missing stack frames")
    return frames[-1]

def physical_digest_update(h,t,pre,prehook,actual,post):
    payload=[t,pre[0],pre[1],prehook,actual,
             post[0] if post is not None else None,
             post[1] if post is not None else None]
    h.update((json.dumps(payload,separators=(",",":"))+"\n").encode("ascii"))

def audit_one(source_bytes, trace_path, receipt, head):
    # Reuse the already independently tested VM-semantics helpers, but pin them
    # to the active production source for this distinct four-case contract.
    core.PIN=ACTIVE_PIN
    mem,b=core.source(source_bytes)
    need(receipt.get("schema")==SCHEMA and receipt.get("source")==ACTIVE_PIN and
         receipt.get("helper")==HELPER_PIN and
         receipt.get("interpreter_adapter")=={"path":INTERPRETER_ADAPTER,"blob":INTERPRETER_ADAPTER_PIN} and
         receipt.get("audit_helpers")==AUDIT_HELPERS and
         receipt.get("references")=={"work_counts":COUNT_REF_PIN,"save":SAVE_REF_PIN} and
         receipt.get("runtime")==RUNTIME and receipt.get("resource_limits")==EXPECTED_RESOURCE_LIMITS and
         receipt.get("head")==head and
         receipt.get("workflow_sha")==head and
         receipt.get("stage1_accepted") is False,"candidate receipt pins")
    need(receipt.get("dispatch_schema")=="qa31cy-dispatch-record-v1",
         "dispatch schema pin")
    need(sha_file(trace_path)==receipt.get("trace_sha256"),"raw trace SHA-256")
    need(receipt.get("force_indices")==force_indices(receipt.get("force_mask",0)),
         "receipt force-mask/index mismatch")
    need(len(receipt.get("output",[]))==7 and
         all(str(x).lstrip("-").isdigit() for x in receipt.get("output",[])),
         "candidate output must be seven signed integer fields")

    strict_conditional=True
    nested_schema=True
    counts=Counter()
    dispatch_counts=Counter()
    dispatch_total=0
    nested_dispatch_total=0
    k_rows=0
    owners=set()
    conditional_frames=0
    last_real_write={}
    prev=None
    prev_stack=None
    tick=0
    physical_hash=hashlib.sha256()
    gate_events=[]
    current_iteration=-1
    enter_records={}
    program_writes={}
    program_write_events=[]
    gate_fetch_records={}
    arm_records={}
    arm_events=[]
    join_records={}
    join_events=[]
    synthetic_records={}

    with gzip.open(str(trace_path),"rt",encoding="ascii") as stream:
        for line in stream:
            row=json.loads(line)
            need(isinstance(row,list) and len(row)==10,"physical trace row schema")
            t,pre,prehook,opcode,stack_before,events,row_gate_events,post,stack_after,dispatches=row
            need(t==tick+1 and t<=300000,"tick order/bound")
            tick=t
            pre=core.state(pre)
            need(type(prehook) is int and type(opcode) is int,"opcode field types")
            need(isinstance(stack_before,list),"stack-before schema")
            if t==1:
                need(pre==[(0,0),(1,0),(0,0),False,False,False],"initial physical state")
            else:
                need(pre==prev,"physical IP continuity")
                need(stack_before==prev_stack,"stack continuity")
            need(mem.get(pre[0],32)==prehook,"pre-hook source/last-write opcode")

            # The only allowed synthetic memory mutation is the selected gate
            # arrow at this exact fetch. Apply it before verifying executed opcode.
            synthetic=[e for e in row_gate_events if e[0]=="synthetic_gate_write"]
            fetches=[e for e in row_gate_events if e[0]=="gate_fetch"]
            need(len(synthetic)<=1 and len(fetches)<=1,"duplicate gate intervention/fetch")
            if synthetic:
                e=synthetic[0]
                need(len(e)==9,"synthetic gate event schema")
                _,idx,et,pos,before,after,writer_tick,writer_ip,writer_value=e
                pos=core.xy(pos)
                writer_ip=core.xy(writer_ip)
                need(et==t and idx in receipt["force_indices"] and pos==GATE and
                     pre[0]==GATE and before==prehook and mem.get(pos,32)==before,
                     "synthetic gate write location/order/preimage")
                previous_writer=last_real_write.get(pos)
                need(previous_writer is not None and previous_writer["tick"]==writer_tick and
                     previous_writer["ip"]==writer_ip and previous_writer["value"]==writer_value==before and
                     previous_writer["opcode"]=="p" and previous_writer["iteration"]==idx,
                     "synthetic gate write is not based on latest real p writer")
                need(after==(118 if before==62 else 62),"synthetic gate arrow is not opposite")
                mem[pos]=after
                synthetic_records[idx]=e
            else:
                need(prehook==opcode,"unforced pre-hook/executed opcode mismatch")

            need(mem.get(pre[0],32)==opcode,"actual executed opcode not source/last-write byte")
            physical_digest_update(physical_hash,t,pre,prehook,opcode,post)
            mem_at_start=dict(mem)
            bounds_at_start=[tuple(b[0]),tuple(b[1]),b[2]]
            frames=[]
            k_events=[]
            pending_put=None
            pending_wraps=[]
            offset=pre[2]

            # ENTER is checked against the source-derived memory and stack
            # before any command on this physical step.
            for e in row_gate_events:
                if e[0]=="enter":
                    need(len(e)==7,"ENTER event schema")
                    _,idx,et,estate,estack,prior,increment=e
                    need(idx==current_iteration+1 and et==t and pre[0]==ENTER and
                         core.state(estate)==pre and estack==stack_before,"ENTER physical identity")
                    need(prior==mem.get(SUM,32) and increment==mem.get(INC,32) and
                         increment==receipt["expected_increments"][idx],
                         "ENTER source-derived prior/increment")
                    need(top_stack(stack_before)==[prior,increment],"ENTER stack operands")
                    current_iteration=idx
                    enter_records[idx]=e
                elif e[0] not in ("program_gate_write","synthetic_gate_write","gate_fetch","arm","join"):
                    raise ValueError("unsupported gate event "+str(e[0]))

            # A gate fetch must be backed by the latest real p-write, and the
            # actual arrow must be the only allowed intervention.
            for e in fetches:
                need(len(e)==10,"gate fetch event schema")
                _,idx,et,pos,physical,executed,forced,writer_tick,writer_ip,writer_value=e
                pos=core.xy(pos)
                writer_ip=core.xy(writer_ip)
                need(idx==len(gate_fetch_records) and idx==current_iteration and et==t and
                     pos==GATE and pre[0]==GATE and physical==prehook and executed==opcode,
                     "gate fetch identity/order")
                writer=last_real_write.get(GATE)
                need(writer is not None and writer["tick"]==writer_tick and
                     writer["ip"]==writer_ip and writer["value"]==writer_value==physical and
                     writer["iteration"]==idx,"gate fetch last-writer provenance")
                wanted_forced=idx in receipt["force_indices"]
                need(bool(forced)==wanted_forced,"gate fetch intervention set")
                wanted_exec=(118 if physical==62 else 62) if wanted_forced else physical
                need(executed==wanted_exec,"actual executed arrow")
                need(stack_before and top_stack(stack_before)==
                     [enter_records[idx][5],abs(enter_records[idx][6])],
                     "gate fetch stack operands")
                gate_fetch_records[idx]=e
            if pre[0]==GATE:
                need(len(fetches)==1,"missing gate fetch event")
            else:
                need(not fetches and not synthetic,"gate event outside GATE")

            # The standard interpreter events are audited independently by the
            # v3.1 core helpers: p/g operands, x/j, bounds, scans, conditionals.
            for i,e in enumerate(events):
                typ=e[0]
                counts[typ]+=1
                if typ=="command":
                    op=e[1]
                    st=core.state(e[2])
                    need(st[2]==offset,"command offset")
                    frames.append((i,e))
                elif typ=="return":
                    need(bool(frames),"orphan command return")
                    start,c=frames.pop()
                    need(c[1]==e[1],"dispatch nesting")
                    op=e[1]
                    a,z=core.state(c[2]),core.state(e[2])
                    if op=="k":
                        k_events.append((c,e))
                    segment=events[start+1:i]
                    if op in "pgxj":
                        need(c[4]==e[4],"frame count")
                        target=core.command(op,a,z,c[3],e[3],segment)
                        if op=="p":
                            owners.add((a[0],target))
                        if op=="j":
                            need(len(pending_wraps)==1,"j normalize event missing")
                            pending_wraps=[]
                    elif strict_conditional and op in core.conditional.OPS:
                        core.conditional.verify_frame(op,c,e,segment,core.state,core.need)
                        conditional_frames+=1
                    elif op=="{":
                        need(c[5] is not None and e[5] is not None and
                             len(e[5])==len(c[5])+1 and z[2]==core.add(a[0],a[1]),
                             "begin block offset")
                        offset=z[2]
                    elif op=="}":
                        need(c[5] is not None and e[5] is not None,"end block snapshots")
                        if len(c[5])<2:
                            need(z[2]==a[2],"end block underflow offset")
                        else:
                            s=list(c[5][-2])
                            need(z[2]==core.popvec(s,a[4]) and len(e[5])==len(c[5])-1,
                                 "end block offset")
                        offset=z[2]
                    elif op=="k":
                        need(z[2]==offset,"nested offset")
                    else:
                        raise ValueError("unclassified command "+op)
                elif typ=="put":
                    need(pending_put is None and frames and frames[-1][1][1]=="p",
                         "unsupported mutation path")
                    p,v=core.xy(e[1]),e[2]
                    need(mem.get(p,32)==e[3] and core.bounds(e[4])==b,"put before")
                    pending_put=[p,v,p in mem,False]
                elif typ in ("dict_set","dict_del"):
                    p=core.xy(e[1])
                    need(pending_put is not None and p==pending_put[0] and
                         not pending_put[3] and mem.get(p,32)==e[2],"unowned dictionary mutation")
                    v,existed=pending_put[1:3]
                    if typ=="dict_set":
                        need(v!=32 and e[3]==v,"dictionary set value")
                        mem[p]=v
                        if not existed:
                            lo=tuple(min(x,y) for x,y in zip(b[0],p))
                            hi=tuple(max(x,y) for x,y in zip(b[1],p))
                            b=[lo,hi,b[2] or lo!=b[0] or hi!=b[1]]
                        if p==GATE:
                            need(frames and frames[-1][1][1]=="p","gate write not a p command")
                            last_real_write[p]={"tick":t,"ip":pre[0],"value":v,
                                                "before":e[2],"opcode":"p","iteration":current_iteration}
                    else:
                        need(v==32 and e[3]==existed,"dictionary delete value")
                        mem.pop(p,None)
                        b[2]=b[2] or existed
                    pending_put[3]=True
                elif typ=="put_after":
                    need(pending_put is not None and pending_put[3] and
                         core.xy(e[1])==pending_put[0] and e[2]==pending_put[1] and
                         mem.get(core.xy(e[1]),32)==e[2] and core.bounds(e[3])==b,
                         "put after")
                    pending_put=None
                elif typ=="get":
                    need(mem.get(core.xy(e[1]),32)==e[2],"g read value")
                elif typ=="normalize":
                    p,d=core.xy(e[1]),core.xy(e[2])
                    need(core.bounds(e[3])==b and core.wrap(p,d,*b[:2])==core.xy(e[4]),
                         "normalize geometry")
                    pending_wraps.append((p,d,core.xy(e[4])))
                elif typ in ("scanwhile","scanuntil"):
                    need(core.bounds(e[4])==b,"scan bounds")
                    endpoint,steps=core.scan(mem,core.xy(e[1]),core.xy(e[2]),e[3],
                                             typ=="scanuntil",*b[:2])
                    need(endpoint==core.xy(e[5]) and steps==pending_wraps,
                         "scan endpoint/wrap sequence")
                    pending_wraps=[]
                elif typ=="getrect":
                    need(core.bounds(e[1])==b,"getrect before")
                    if b[2]:
                        need(bool(mem),"empty getrect")
                        b=[tuple(min(p[i] for p in mem) for i in (0,1)),
                           tuple(max(p[i] for p in mem) for i in (0,1)),False]
                    need(core.bounds(e[2])==b and [core.xy(v) for v in e[3]]==b[:2],
                         "getrect result")
                else:
                    raise ValueError("unsupported interpreter event "+str(typ))

            # Cross-check the collector's explicit p-write landmark only after
            # the corresponding real dictionary write has been independently
            # reconstructed above.
            for e in row_gate_events:
                if e[0]=="program_gate_write":
                    need(len(e)==8,"program gate write event schema")
                    _,idx,et,pos,before,value,source_ip,op=e
                    pos=core.xy(pos); source_ip=core.xy(source_ip)
                    writer=last_real_write.get(GATE)
                    need(idx==current_iteration and et==t and pos==GATE and
                         source_ip==pre[0] and op==ord("p") and writer is not None and
                         writer["tick"]==t and writer["ip"]==source_ip and
                         writer["value"]==value and writer["before"]==before and writer["opcode"]=="p",
                         "program gate p-write provenance")
                    program_writes[idx]=e
                    program_write_events.append(e)
                elif e[0]=="arm":
                    need(len(e)==6,"arm event schema")
                    _,idx,et,arm_state,arm_opcode,arm_stack=e
                    arm_state=core.state(arm_state)
                    fetch=gate_fetch_records.get(idx)
                    need(fetch is not None and et==t and arm_state[0] in (PLUS,MINUS) and
                         arm_stack==stack_before and arm_state[0]==pre[0] and
                         arm_opcode==prehook==opcode,"arm landmark identity")
                    wanted_pos=PLUS if fetch[5]==62 else MINUS
                    wanted_opcode=ord("+") if fetch[5]==62 else ord("-")
                    need(pre[0]==wanted_pos and opcode==wanted_opcode,
                         "execution did not follow selected arithmetic arm")
                    arm_records[idx]=e
                    arm_events.append(e)
                elif e[0]=="join":
                    need(len(e)==6,"join event schema")
                    _,idx,et,join_state,join_opcode,join_stack=e
                    join_state=core.state(join_state)
                    enter=enter_records.get(idx)
                    fetch=gate_fetch_records.get(idx)
                    arm=arm_records.get(idx)
                    need(enter is not None and fetch is not None and arm is not None and
                         et==t and join_state[0]==JOIN and join_state[0]==pre[0] and
                         join_opcode==prehook==opcode and join_stack==stack_before,
                         "JOIN landmark identity/order")
                    forced=idx in receipt["force_indices"]
                    wanted=enter[5]+(-enter[6] if forced else enter[6])
                    need(top_stack(stack_before)==[wanted,5],"wrong stack at arithmetic JOIN")
                    join_records[idx]=e
                    join_events.append(e)

            need(not frames and pending_put is None and not pending_wraps,"unclosed interpreter events")
            if nested_schema:
                core.scan_oracle.verify_dispatch_row(
                    mem_at_start,bounds_at_start,pre,post,events,dispatches,
                    k_events,opcode,core.need)
                for record in dispatches:
                    dispatch_total+=1
                    dispatch_counts[record["op"]]+=1
                    if record["depth"]>0:
                        nested_dispatch_total+=1
                if opcode==ord("k") and not pre[3]:
                    k_rows+=1
            if not pre[3] and chr(opcode) in "pgxj{}k":
                need(bool(events) and events[0][0]=="command" and events[0][1]==chr(opcode),
                     "missing direct dispatch")
            next_state=core.state(post) if post is not None else None
            core.verify_literal_step(pre,opcode,events,next_state,mem,b)
            core.verify_fixed_step(pre,opcode,next_state,mem,b)
            core.direct_successor.verify(pre,opcode,events,next_state,mem,b,
                                         core.state,core.literal_walk,core.need)
            core.mode_successor.verify(pre,opcode,next_state,mem,b,
                                       core.literal_walk,core.scan,core.need)
            core.conditional.verify_direct(pre,opcode,events,next_state,mem,b,
                                           core.state,core.literal_walk,core.need)
            if next_state is not None:
                need(next_state[2]==offset,"unexplained offset transition")
            else:
                need(t==receipt["ticks"],"premature halt")

            gate_events.extend(row_gate_events)
            prev=next_state
            prev_stack=stack_after

    need(tick==receipt["ticks"] and tick>0 and prev is None,"halt/trace length")
    need(dict(counts)==receipt["event_counts"],"event counts")
    need(dispatch_total==receipt.get("dispatch_count"),"dispatch total")
    need(nested_dispatch_total==receipt.get("nested_dispatch_count"),"nested dispatch total")
    need(dict(dispatch_counts)==receipt.get("dispatch_counts"),"dispatch opcode counts")
    need(k_rows==receipt.get("k_rows"),"k row count")
    need(physical_hash.hexdigest()==receipt.get("physical_stream_sha256"),
         "ordered physical stream digest")
    need(gate_events==receipt.get("gate_events"),"gate event receipt mismatch")

    # Validate exact six-iteration sequence and all 24 crossing landmarks.
    need(len(enter_records)==6 and len(program_writes)==6 and len(program_write_events)==6 and
         len(gate_fetch_records)==6 and len(arm_records)==6 and len(arm_events)==6 and
         len(join_records)==6 and len(join_events)==6,"incomplete or duplicate six-iteration landmarks")
    need([e[1] for e in program_write_events]==list(range(6)) and
         [e[1] for e in arm_events]==list(range(6)) and
         [e[1] for e in join_events]==list(range(6)),
         "duplicate/missing per-iteration program-write, arm or join events")
    forced=receipt["force_indices"]
    for idx in range(6):
        en=enter_records[idx]
        wr=program_writes[idx]
        fe=gate_fetch_records[idx]
        ar=arm_records[idx]
        jo=join_records[idx]
        need(en[2]<wr[2]<fe[2]<=ar[2]<jo[2],"ENTER/write/fetch/arm/JOIN order")
        need(wr[5]==fe[4] and fe[4]==(118 if receipt["expected_increments"][idx]<0 else 62),
             "pre-hook arrow/write mismatch")
        need(bool(fe[6])==(idx in forced),"intervention selection")
        need(fe[5]==((118 if fe[4]==62 else 62) if idx in forced else fe[4]),
             "executed arrow mismatch")
        if idx:
            previous=join_records[idx-1]
            previous_sum=top_stack(previous[5])[0]
            need(en[5]==previous_sum,"sum accumulator did not carry across iterations")
    expected_synthetic=sorted(forced)
    actual_synthetic=sorted(e[1] for e in gate_events if e[0]=="synthetic_gate_write")
    need(actual_synthetic==expected_synthetic,"synthetic writes outside exact intervention set")
    need(receipt.get("ticks")<=300000 and receipt.get("elapsed_seconds",0)<=220,
         "candidate resource receipt")
    return {
        "case":receipt["case"],"ticks":tick,"event_counts":dict(counts),
        "dispatch_count":dispatch_total,"nested_dispatch_count":nested_dispatch_total,
        "dispatch_counts":dict(dispatch_counts),"k_rows":k_rows,
        "conditional_frames":conditional_frames,
        "owners":[[list(a),list(b)] for a,b in sorted(owners)],
        "gate_event_count":len(gate_events),
        "physical_stream_sha256":physical_hash.hexdigest(),
        "stage1_accepted":False
    }

def verify_manifest(run_dir):
    path=Path(run_dir)/"SHA256SUMS"
    need(path.is_file(),"missing pre-audit SHA256SUMS manifest")
    seen=set()
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        need("  " in line,"malformed SHA256SUMS row")
        digest,rel=line.split("  ",1)
        rel=rel[2:] if rel.startswith("./") else rel
        need(len(digest)==64 and all(ch in "0123456789abcdef" for ch in digest),
             "malformed SHA256 digest")
        need(rel not in seen,"duplicate manifest path")
        target=Path(run_dir)/rel
        need(target.is_file() and sha_file(target)==digest,"manifest hash mismatch: "+rel)
        seen.add(rel)
    required={"run_summary.json","reference_receipts.json","exit_codes.txt"}
    for label in EXPECTED_CASES:
        required.add("candidates/"+label+"/candidate_receipt.json")
        required.add("candidates/"+label+"/trace.jsonl.gz")
        required.add("candidates/"+label+"/input.txt")
        required.add("candidates/"+label+"/stdout.txt")
    for role in (
        "positive_healthy_counts","positive_healthy_save_c","positive_healthy_save_t",
        "positive_forced_mask33_counts","negative_healthy_counts","negative_healthy_save_c",
        "negative_healthy_save_t","negative_forced_mask33_counts"):
        required.add("references/"+role+".input.txt")
        required.add("references/"+role+".stdout.txt")
        required.add("references/"+role+".stderr.txt")
        required.add("references/"+role+".receipt.json")
    need(required.issubset(seen),"manifest omits required evidence files")
    return len(seen)

def audit_run(run_dir, source_path, head, output_path, runtime_path=None):
    run_dir=Path(run_dir)
    manifest_entries=verify_manifest(run_dir)
    source_bytes=Path(source_path).read_bytes()
    summary=json.loads((run_dir/"run_summary.json").read_text())
    refs=json.loads((run_dir/"reference_receipts.json").read_text())
    need(summary.get("schema")=="qa31cz-sixth-digit-run-summary-v1" and
         summary.get("project_id")=="PC-BRANCH-BEFUNGE98-KYRGYZ" and
         summary.get("head")==head and summary.get("source")==ACTIVE_PIN and
         summary.get("runtime")==RUNTIME and summary.get("resource_limits")==EXPECTED_RESOURCE_LIMITS and
         summary.get("helper")==HELPER_PIN and
         summary.get("interpreter_adapter")=={"path":INTERPRETER_ADAPTER,"blob":INTERPRETER_ADAPTER_PIN} and
         summary.get("audit_helpers")==AUDIT_HELPERS and summary.get("workflow_sha")==head and
         summary.get("stage1_accepted") is False,
         "run summary pins")
    need(summary.get("candidate_runs")==4 and summary.get("reference_invocations")==8 and
         len(refs)==8 and len(summary.get("candidate_exit_codes",{}))==4,
         "run cardinality")
    need(set(summary["candidate_exit_codes"])==set(EXPECTED_CASES) and
         all(v==0 for v in summary["candidate_exit_codes"].values()),"candidate exit codes")
    need(set(summary.get("candidate_receipts",{}))==set(EXPECTED_CASES),
         "candidate receipt cardinality")
    need(all(r.get("exit_code")==0 for r in refs),"Native reference exit codes")
    need(summary.get("reference_exit_codes")==[r.get("exit_code") for r in refs],
         "reference exit-code manifest")
    need(summary.get("references")==refs,"reference receipt copies differ")
    need(git_blob(Path("qa/stage1_native_diverse_geometry.py").read_bytes())==HELPER_PIN,
         "Native helper Git blob mismatch")
    need(git_blob(Path(INTERPRETER_ADAPTER).read_bytes())==INTERPRETER_ADAPTER_PIN,
         "Native interpreter adapter Git blob mismatch")
    for path,pin in AUDIT_HELPERS.items():
        need(git_blob(Path(path).read_bytes())==pin,"independent audit helper Git blob mismatch: "+path)
    need(runtime_path is not None and sha_file(runtime_path)==RUNTIME,
         "PyFunge runtime archive SHA mismatch or missing runtime file")
    need(git_blob(Path("reference/work_counts.b98").read_bytes())==COUNT_REF_PIN and
         git_blob(Path("reference/save.b98").read_bytes())==SAVE_REF_PIN,
         "Native reference Git blob mismatch")

    by_role={r["role"]:r for r in refs}
    expected_roles={
        "positive_healthy_counts","positive_healthy_save_c","positive_healthy_save_t",
        "positive_forced_mask33_counts","negative_healthy_counts",
        "negative_healthy_save_c","negative_healthy_save_t","negative_forced_mask33_counts"}
    need(set(by_role)==expected_roles,"reference role cardinality/identity")
    for role,r in by_role.items():
        wanted=COUNT_REF_PIN if role.endswith("_counts") else SAVE_REF_PIN
        need(r["reference_blob"]==wanted and r.get("stdout","").split()==r.get("output"),
             "reference blob/stdout pin "+role)
    audit_results={}
    for label,contract in EXPECTED_CASES.items():
        cdir=run_dir/"candidates"/label
        receipt=json.loads((cdir/"candidate_receipt.json").read_text())
        need(receipt["head"]==head and receipt["workflow_sha"]==head and
             receipt==summary["candidate_receipts"][label],
             "candidate receipt summary/readback "+label)
        need(receipt["case"]==label and receipt["input"]==contract["fields"] and
             receipt["expected_increments"]==contract["increments"] and
             receipt["force_mask"]==contract["mask"] and
             receipt["force_indices"]==force_indices(contract["mask"]),
             "candidate case identity "+label)
        result=audit_one(source_bytes,cdir/"trace.jsonl.gz",receipt,head)
        audit_results[label]=result

    expected={}
    for sign in ("positive","negative"):
        fields=EXPECTED_CASES[sign+"_healthy"]["fields"]
        count=by_role[sign+"_healthy_counts"]["output"]
        save_c=by_role[sign+"_healthy_save_c"]["output"]
        save_t=by_role[sign+"_healthy_save_t"]["output"]
        need(len(count)==5 and len(save_c)==1 and len(save_t)==1,
             "Native reference output partition")
        healthy=count+save_c+save_t
        need(len(healthy)==7,"healthy reference output shape")
        need(by_role[sign+"_healthy_counts"]["input"]==" ".join(map(str,fields))+"\n",
             "healthy count reference input")
        need(by_role[sign+"_healthy_save_c"]["input"]=="%s %s\n"%(fields[0],fields[1]),
             "healthy C SAVE reference input")
        need(by_role[sign+"_healthy_save_t"]["input"]=="%s %s\n"%(fields[2],fields[3]),
             "healthy T SAVE reference input")
        forced_contract=EXPECTED_CASES[sign+"_forced_mask33"]
        z=sum(value for i,value in enumerate(forced_contract["increments"])
              if forced_contract["mask"] & (1<<i))
        forced_fields=signed_fields(fields,z)
        forced_role=sign+"_forced_mask33_counts"
        need(by_role[forced_role]["input"]==" ".join(map(str,forced_fields))+"\n",
             "counterfactual reference input")
        need(len(by_role[forced_role]["output"])==5,"forced count reference output shape")
        forced=by_role[forced_role]["output"]+healthy[5:]
        expected[sign+"_healthy"]=healthy
        expected[sign+"_forced_mask33"]=forced
        delta=[int(forced[i])-int(healthy[i]) for i in range(7)]
        wanted=[-2*z,-2*z,0,-4*z,0,0,0]
        need(delta==wanted,"six-iteration causal delta "+sign)
        need(forced[5:]==healthy[5:],"SAVE output changed under forced gate "+sign)
    for label,want in expected.items():
        got=json.loads((run_dir/"candidates"/label/"candidate_receipt.json").read_text())["output"]
        need(got==want,"candidate/reference output mismatch "+label)
        need(summary["expected_outputs"][label]==want,"driver/reference expectation mismatch "+label)
    need(summary.get("overall_pass") is True,"collector run summary not PASS")
    result={
        "schema":"qa31cz-independent-audit-result-v1",
        "project_id":"PC-BRANCH-BEFUNGE98-KYRGYZ",
        "head":head,
        "candidate_audits":audit_results,
        "reference_invocations":len(refs),
        "candidate_runs":4,
        "crossings":24,
        "physical_streams_verified":4,
        "reference_outputs_verified":8,
        "pre_audit_manifest_entries":manifest_entries,
        "stage1_accepted":False,
        "overall_pass":True
    }
    Path(output_path).write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    return result

def selftest():
    core.selftest()
    need(core.state([[0,0],[1,0],[0,0],False,False,False])==
         [(0,0),(1,0),(0,0),False,False,False],"state snapshot schema selftest")
    need(force_indices(0)==[] and force_indices(33)==[0,5],"mask selftest")
    need(git_blob(b"")== "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391","Git blob NUL selftest")
    for sign,expected in (("positive",1700017),("negative",-1700017)):
        case=EXPECTED_CASES[sign+"_forced_mask33"]
        need(sum(case["increments"])==(1718717 if sign=="positive" else -1718717),
             "six-digit total selftest")
        need(sum(v for i,v in enumerate(case["increments"]) if case["mask"] & (1<<i))==expected,
             "mask-selected sum selftest")
    pos=EXPECTED_CASES["positive_healthy"]["fields"]
    neg=EXPECTED_CASES["negative_healthy"]["fields"]
    need(signed_fields(pos,1700017)==[1,790108,1,891209],"positive counterfactual selftest")
    need(signed_fields(neg,-1700017)==[0,790108,0,891209],"negative counterfactual selftest")
    for z in (1700017,-1700017):
        delta=[-2*z,-2*z,0,-4*z,0,0,0]
        need(delta[2]==0 and delta[3]==-4*z and delta[4:]==[0,0,0],
             "delta selftest")
    print("QA31CZ_AUDITOR_SELFTEST_PASS core=PASS mask33=PASS arithmetic=PASS")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--selftest",action="store_true")
    p.add_argument("--run-dir")
    p.add_argument("--source",default="src/work_counts.b98")
    p.add_argument("--head",default=os.environ.get("GITHUB_SHA",""))
    p.add_argument("--output")
    p.add_argument("--runtime")
    a=p.parse_args()
    if a.selftest:
        selftest()
        return
    need(a.run_dir and a.output and a.head,"--run-dir, --output and --head required")
    result=audit_run(a.run_dir,a.source,a.head,a.output,a.runtime)
    print("QA31CZ_INDEPENDENT_AUDIT_PASS",json.dumps(result,sort_keys=True))

if __name__=="__main__":
    main()
