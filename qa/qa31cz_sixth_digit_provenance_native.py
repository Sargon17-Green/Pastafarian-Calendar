#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""QA31CZ Python 2.7 bounded physical collector. No production-source edits."""
from __future__ import print_function
import argparse
import collections
import gzip
import hashlib
import json
import os
import subprocess
import sys
import time
import StringIO

import stage1_native_current_fork_route_differential as native
Program=native.Program
Befunge98=native.Befunge98
BufferedPlatform=native.BufferedPlatform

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
SOURCE = "src/work_counts.b98"
REF_COUNTS = "reference/work_counts.b98"
REF_SAVE = "reference/save.b98"
COMMAND = ["pyfunge", "--disable-fprint", "--no-concurrent",
           "--no-filesystem", "-v98", "-d2"]
ENTER, GATE, PLUS, MINUS, JOIN = (959,1050),(1020,1046),(1021,1046),(1020,1047),(961,1050)
INC, SUM = (43,1702),(53,1704)
MASK = 33
CASES = [
    {"label":"positive_healthy","fields":(0,909909,0,808808),
     "increments":[17,0,1700,17000,0,1700000],"mask":0},
    {"label":"positive_forced_mask33","fields":(0,909909,0,808808),
     "increments":[17,0,1700,17000,0,1700000],"mask":33},
    {"label":"negative_healthy","fields":(1,909909,1,808808),
     "increments":[-17,0,-1700,-17000,0,-1700000],"mask":0},
    {"label":"negative_forced_mask33","fields":(1,909909,1,808808),
     "increments":[-17,0,-1700,-17000,0,-1700000],"mask":33},
]

def need(ok, why):
    if not ok:
        raise AssertionError(why)

def git_blob(data):
    return hashlib.sha1("blob %d\0" % len(data) + data).hexdigest()

def sha_file(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        while True:
            b=f.read(1<<18)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def usable_ipv6_defaults(lines):
    count=0
    for line in lines:
        fields=line.split()
        need(len(fields)==10,"malformed IPv6 route row")
        if fields[0]=="0"*32 and fields[1].lower()=="00":
            flags=int(fields[8],16)
            # Linux installs an unreachable ::/0 reject sentinel on lo.
            # Ignore only this non-forwarding route, never a usable default.
            reject_sentinel=(fields[9]=="lo" and fields[4]=="0"*32 and
                             fields[5].lower()=="ffffffff" and
                             flags & 0x200 and not flags & 1)
            if not reject_sentinel:
                count+=1
    return count

def resource_limits():
    def read(path):
        with open(path,"r") as f:
            return f.read().strip()
    need(os.path.exists("/sys/fs/cgroup/cpu.max") and
         os.path.exists("/sys/fs/cgroup/memory.max") and
         os.path.exists("/sys/fs/cgroup/pids.max"),"cgroup v2 limits unavailable")
    cpu=read("/sys/fs/cgroup/cpu.max")
    memory=read("/sys/fs/cgroup/memory.max")
    pids=read("/sys/fs/cgroup/pids.max")
    ipv4=0
    with open("/proc/net/route","r") as f:
        lines=f.read().splitlines()[1:]
    for line in lines:
        fields=line.split()
        if len(fields)>1 and fields[1]=="00000000":
            ipv4+=1
    interfaces=sorted(os.listdir("/sys/class/net"))
    need(interfaces==["lo"],"unexpected network interfaces: "+str(interfaces))
    ipv6=0
    if os.path.exists("/proc/net/ipv6_route"):
        with open("/proc/net/ipv6_route","r") as f:
            rows=f.read().splitlines()
        ipv6=usable_ipv6_defaults(rows)
        print("QA31CZ_IPV6_ROUTES "+repr(rows))
    result={"cgroup_version":2,"cpu_max":cpu,"memory_max":memory,
            "pids_max":pids,"ipv4_default_routes":ipv4,"ipv6_default_routes":ipv6}
    need(result==EXPECTED_RESOURCE_LIMITS,"actual cgroup/network limits differ: "+str(result))
    return result

def signed_fields(fields, shift):
    result=[]
    for flag,magnitude in (fields[:2],fields[2:]):
        value=(-magnitude if flag else magnitude)-shift
        result.extend((int(value<0),abs(value)))
    return tuple(result)

def force_indices(mask):
    return [i for i in range(6) if mask & (1<<i)]

def vector(v):
    return list(v) if v is not None else None

def state(ip):
    return [vector(ip.position),vector(ip.delta),vector(ip.offset),
            bool(ip.stringmode),bool(ip.queuemode),bool(ip.invertmode)]

def stack_frames(ip):
    return [list(frame) for frame in ip.stack.sstack]

def bounds(space):
    return [vector(space.boundmin),vector(space.boundmax),bool(space.rectchanged)]

def verify_pins(runtime):
    code=open(SOURCE,"rb").read()
    helper=open("qa/stage1_native_diverse_geometry.py","rb").read()
    adapter=open(INTERPRETER_ADAPTER,"rb").read()
    counts=open(REF_COUNTS,"rb").read()
    save=open(REF_SAVE,"rb").read()
    need(git_blob(code)==ACTIVE_PIN,"active source Git blob mismatch")
    need(git_blob(helper)==HELPER_PIN,"Native helper Git blob mismatch")
    need(git_blob(adapter)==INTERPRETER_ADAPTER_PIN,"Native interpreter adapter Git blob mismatch")
    for path,pin in AUDIT_HELPERS.items():
        need(git_blob(open(path,"rb").read())==pin,"independent audit helper Git blob mismatch: "+path)
    need(git_blob(counts)==COUNT_REF_PIN and git_blob(save)==SAVE_REF_PIN,
         "Native reference Git blob mismatch")
    need(sha_file(runtime)==RUNTIME,"PyFunge runtime archive SHA mismatch")
    return code

def selftest():
    need(resource_limits()==EXPECTED_RESOURCE_LIMITS,"resource preflight selftest")
    pos=CASES[0]["fields"]
    neg=CASES[2]["fields"]
    need(force_indices(0)==[] and force_indices(33)==[0,5],"mask 33 selection")
    need(sum(CASES[0]["increments"])==1718717,"positive six-digit total")
    need(sum(CASES[2]["increments"])==-1718717,"negative six-digit total")
    for case in (CASES[1],CASES[3]):
        expected=1700017 if case["fields"][0]==0 else -1700017
        need(sum(case["increments"][i] for i in force_indices(case["mask"]))==expected,
             "forced contribution sum")
    reject="0"*32+" 00 "+"0"*32+" 00 "+"0"*32+" ffffffff 00000001 00000000 00200200 lo"
    usable=reject.replace("00200200 lo","00000001 eth0")
    need(usable_ipv6_defaults([reject,reject])==0,"reject sentinel selftest")
    need(usable_ipv6_defaults([reject,usable])==1,"usable default selftest")
    need(usable_ipv6_defaults([reject.replace("00200200","00200201")])==1,
         "reject/up ambiguity must fail closed")
    need(usable_ipv6_defaults([reject.replace(" lo"," eth0")])==1,
         "non-loopback reject must fail closed")
    need(signed_fields(pos,1700017)==(1,790108,1,891209),"positive counterfactual")
    need(signed_fields(neg,-1700017)==(0,790108,0,891209),"negative counterfactual")
    for z in (1700017,-1700017):
        delta=[-2*z,-2*z,0,-4*z,0,0,0]
        need(len(delta)==7 and delta[2]==0 and delta[4:]==[0,0,0],
             "seven-field delta shape")
    need(len(CASES)==4 and sum(len(c["increments"]) for c in CASES)==24,
         "four-run/24-crossing contract")
    print("QA31CZ_COLLECTOR_SELFTEST_PASS cases=4 crossings=24 mask=33")

def run_candidate(case, outdir, runtime):
    limits=resource_limits()
    code=verify_pins(runtime)
    label=case["label"]
    fields=tuple(case["fields"])
    increments=list(case["increments"])
    force_mask=int(case["mask"])
    expected_forced=force_indices(force_mask)
    os.makedirs(outdir) if not os.path.isdir(outdir) else None

    stdout=StringIO.StringIO()
    input_text=" ".join(map(str,fields))+"\n"
    program=Program(Befunge98,platform=BufferedPlatform(
        [],{},stdin=StringIO.StringIO(input_text),stdout=stdout))
    program.load_code(code)
    program.create_ip()
    need(len(program.ips)==1,"candidate must start with one IP")
    ip=program.ips[0]
    space=program.space
    tick=[0]
    active=[]
    events=[]
    counts={}
    dispatches=[]
    dispatch_stack=[]
    dispatch_order=[0]
    dispatch_total=[0]
    nested_dispatch_total=[0]
    dispatch_counts={}
    enter_count=[0]
    gate_fetches=[0]
    current_iteration=[-1]
    current_prior=[None]
    last_gate_writer=[None]
    k_rows=[0]
    synthetic_flag=[False]
    current_gate_events=[None]
    all_gate_events=[]
    route=hashlib.sha256()
    trace_path=os.path.join(outdir,"trace.jsonl.gz")
    trace_file=open(trace_path,"wb")
    trace=gzip.GzipFile(fileobj=trace_file,mode="wb")
    old_step=program.execute_step
    original={}
    watched=None

    def emit(e):
        events.append(e)
        counts[e[0]]=counts.get(e[0],0)+1

    def dispatch_begin(op,current,kind):
        parent=dispatch_stack[-1] if dispatch_stack else None
        parent_iteration=None
        if parent is not None and parent["op"]=="k":
            parent_iteration=parent["_next_iteration"]
            parent["_next_iteration"]+=1
        dispatch_order[0]+=1
        record={"id":len(dispatches)+1,"op":op,"kind":kind,
            "parent_id":parent["id"] if parent is not None else None,
            "parent_iteration":parent_iteration,"depth":len(dispatch_stack),
            "entry_order":dispatch_order[0],"entry_state":state(current),
            "entry_frames":stack_frames(current),"_next_iteration":0}
        dispatches.append(record)
        dispatch_stack.append(record)
        active.append(op)
        return record

    def dispatch_finish(record,current,status):
        dispatch_order[0]+=1
        record["exit_order"]=dispatch_order[0]
        record["exit_state"]=state(current)
        record["exit_frames"]=stack_frames(current)
        record["exit_status"]=status
        need(dispatch_stack and dispatch_stack[-1] is record,
             "nested dispatch stack mismatch")
        dispatch_stack.pop()
        need(active and active[-1]==record["op"],"nested active stack mismatch")
        active.pop()
        record.pop("_next_iteration",None)

    def wrapper(name,old):
        def call(*args,**kwargs):
            before=bounds(space)
            if name=="get":
                result=old(*args,**kwargs)
                if active and active[-1]=="g":
                    emit(["get",vector(args[0]),result])
                return result
            if name=="normalize":
                result=old(*args,**kwargs)
                emit([name,vector(args[0]),vector(args[1]),before,vector(result)])
                return result
            if name in ("scanwhile","scanuntil"):
                result=old(*args,**kwargs)
                emit([name,vector(args[0]),vector(args[1]),args[2],before,vector(result)])
                return result
            if name=="put":
                pos,val=args[:2]
                posv=vector(pos)
                before_value=original["get"](pos)
                emit(["put",posv,val,before_value,before,list(active)])
                result=old(*args,**kwargs)
                after_value=original["get"](pos)
                emit(["put_after",posv,after_value,bounds(space)])
                if tuple(posv)==GATE and active and active[-1]=="p":
                    writer={"iteration":current_iteration[0],"tick":tick[0],
                            "ip":vector(ip.position),"value":int(val),
                            "before":int(before_value),"opcode":ord("p"),"prior":current_prior[0]}
                    last_gate_writer[0]=writer
                    need(current_gate_events[0] is not None,
                         "gate write outside physical step")
                    current_gate_events[0].append([
                        "program_gate_write",writer["iteration"],writer["tick"],
                        posv,writer["before"],writer["value"],writer["ip"],writer["opcode"]])
                return result
            if name=="putspace":
                emit([name,vector(args[0]),len(args[1]),before,list(active)])
                result=old(*args,**kwargs)
                emit(["putspace_after",bounds(space)])
                return result
            if name=="notifyrect":
                result=old(*args,**kwargs)
                emit([name,vector(args[0]),vector(args[1]),before,bounds(space)])
                return result
            if name=="getrect":
                result=old(*args,**kwargs)
                emit([name,before,bounds(space),[vector(v) for v in result]])
                return result
            raise AssertionError(name)
        return call

    class WatchedDict(dict):
        def __setitem__(self,key,val):
            if not synthetic_flag[0]:
                emit(["dict_set",vector(key),self.get(key,32),val,list(active)])
            return dict.__setitem__(self,key,val)
        def __delitem__(self,key):
            if not synthetic_flag[0]:
                emit(["dict_del",vector(key),self.get(key,32),key in self,list(active)])
            return dict.__delitem__(self,key)
        def update(self,*a,**k):
            raise AssertionError("unclassified dict.update")
        def clear(self):
            raise AssertionError("unclassified dict.clear")
        def pop(self,*a):
            raise AssertionError("unclassified dict.pop")
        def popitem(self):
            raise AssertionError("unclassified dict.popitem")
        def setdefault(self,*a,**k):
            raise AssertionError("unclassified dict.setdefault")

    space.space=WatchedDict(space.space)
    watched=space.space
    for name in ("get","put","putspace","notifyrect","getrect","normalize","scanwhile","scanuntil"):
        original[name]=getattr(space,name)
        setattr(space,name,wrapper(name,original[name]))

    def command_hook(op,old):
        def call(current):
            parent=dispatch_stack[-1] if dispatch_stack else None
            record=None
            if parent is not None or op in ("k",";"):
                record=dispatch_begin(op,current,"command")
            else:
                active.append(op)
            watched_op=op in "pgxj{}k_|w"
            if watched_op:
                emit(["command",op,state(current),list(current.stack[-1]),len(current.stack),
                      [list(frame) for frame in current.stack.sstack] if op in "{}" else None])
            status="returned"
            try:
                result=old(current)
            except BaseException as exc:
                status="raised:"+exc.__class__.__name__
                raise
            finally:
                if watched_op:
                    emit(["return",op,state(current),list(current.stack[-1]),len(current.stack),
                          [list(frame) for frame in current.stack.sstack] if op in "{}" else None])
                if record is not None:
                    dispatch_finish(record,current,status)
                else:
                    active.pop()
            return result
        return call

    old_command=program.semantics.command
    def semantics_command(current):
        if dispatch_stack:
            codepoint=int(original["get"](current.position))
            if current.stringmode or codepoint not in current.commands:
                kind="stringmode" if current.stringmode else "undefined"
                record=dispatch_begin(chr(codepoint),current,kind)
                status="returned"
                try:
                    return old_command(current)
                except BaseException as exc:
                    status="raised:"+exc.__class__.__name__
                    raise
                finally:
                    dispatch_finish(record,current,status)
        return old_command(current)
    program.semantics.command=semantics_command
    for op,method in list(ip.commands.items()):
        ip.commands[op]=command_hook(chr(op),method)

    def step(self):
        tick[0]+=1
        need(not dispatch_stack,"dispatch stack leaked between steps")
        del dispatches[:]
        dispatch_order[0]=0
        need(tick[0]<=300000 and len(self.ips)==1 and self.ips[0] is ip,
             "single-IP/300000-step bound")
        need(self.space.space is watched,"space backing replaced")
        need(not ip.fploaded,"fingerprint outside audit scope")
        del events[:]
        gate_events=[]
        current_gate_events[0]=gate_events
        pre=state(ip)
        stack_before=stack_frames(ip)
        prehook=int(original["get"](ip.position))
        actual=prehook
        pos=tuple(ip.position)

        if pos==ENTER:
            index=enter_count[0]
            need(index<6,"unexpected seventh ENTER")
            current_iteration[0]=index
            enter_count[0]+=1
            prior=int(original["get"](type(ip.position)(SUM)))
            current_prior[0]=prior
            increment=int(original["get"](type(ip.position)(INC)))
            need(increment==increments[index],"wrong signed contribution at ENTER")
            need(stack_before[-1]==[prior,increment],
                 "ENTER stack is not [prior_sum,signed_increment]")
            gate_events.append(["enter",index,tick[0],pre,stack_before,prior,increment])

        if pos==GATE:
            index=gate_fetches[0]
            need(index<6 and index==current_iteration[0],"gate fetch iteration order")
            writer=last_gate_writer[0]
            need(writer is not None and writer["iteration"]==index and
                 writer["tick"]<tick[0] and writer["value"]==prehook,
                 "gate fetch lacks matching latest real p-writer")
            need(prehook==(118 if increments[index]<0 else 62),
                 "pre-hook arrow disagrees with signed increment")
            need(stack_before[-1]==[current_prior[0],abs(increments[index])],
                 "gate fetch stack is not [prior_sum, absolute_increment]")
            forced=bool(force_mask & (1<<index))
            if forced:
                opposite=118 if prehook==62 else 62
                synthetic_flag[0]=True
                try:
                    original["put"](ip.position,opposite)
                finally:
                    synthetic_flag[0]=False
                gate_events.append(["synthetic_gate_write",index,tick[0],vector(ip.position),
                                    prehook,opposite,writer["tick"],writer["ip"],writer["value"]])
            actual=int(original["get"](ip.position))
            gate_events.append(["gate_fetch",index,tick[0],vector(ip.position),
                                prehook,actual,forced,writer["tick"],writer["ip"],writer["value"]])
            gate_fetches[0]+=1
        elif pos in (PLUS,MINUS):
            gate_events.append(["arm",current_iteration[0],tick[0],pre,prehook,stack_before])
        elif pos==JOIN:
            gate_events.append(["join",current_iteration[0],tick[0],pre,prehook,stack_before])

        result=None
        error=None
        if actual==ord("k") and not pre[3]:
            k_rows[0]+=1
        try:
            result=old_step()
            return result
        except BaseException as exc:
            error=exc.__class__.__name__
            raise
        finally:
            post=state(ip) if self.ips else None
            stack_after=stack_frames(ip) if self.ips else None
            need(not active,"unbalanced active command stack")
            need(not dispatch_stack,"unbalanced nested dispatch")
            need(not ip.fploaded,"fingerprint outside audit scope")
            need(self.space.space is watched,"space backing replaced")
            for record in dispatches:
                need(record.get("exit_order") is not None,"incomplete nested dispatch")
                dispatch_total[0]+=1
                dispatch_counts[record["op"]]=dispatch_counts.get(record["op"],0)+1
                if record["depth"]>0:
                    nested_dispatch_total[0]+=1
            row=[tick[0],pre,prehook,actual,stack_before,events,gate_events,
                 post,stack_after,dispatches]
            trace.write((json.dumps(row,separators=(",",":"))+"\n").encode("ascii"))
            physical=[tick[0],pre[0],pre[1],prehook,actual,
                      post[0] if post is not None else None,
                      post[1] if post is not None else None]
            route.update((json.dumps(physical,separators=(",",":"))+"\n").encode("ascii"))
            all_gate_events.extend(gate_events)
            if error is not None:
                print("QA31CZ_STEP_ERROR",tick[0],error)
                sys.stdout.flush()

    program.execute_step=step.__get__(program,program.__class__)
    started=time.time()
    try:
        program.execute()
    finally:
        trace.close()
        trace_file.close()
    elapsed=time.time()-started
    need(not program.ips,"candidate did not halt")
    need(tick[0]<=300000 and elapsed<=220.0,"candidate step/time bound")
    need(enter_count[0]==6 and gate_fetches[0]==6,"candidate did not complete six iterations")
    need([e[1] for e in all_gate_events if e[0]=="synthetic_gate_write"]==expected_forced,
         "synthetic gate intervention set")
    output=stdout.getvalue().split()
    need(len(output)==7,"candidate output must contain seven fields")
    receipt={
        "schema":"qa31cz-sixth-digit-provenance-v1",
        "project_id":"PC-BRANCH-BEFUNGE98-KYRGYZ",
        "case":label,
        "input":list(fields),
        "force_mask":force_mask,
        "force_indices":expected_forced,
        "expected_increments":increments,
        "source":ACTIVE_PIN,
        "helper":HELPER_PIN,
        "interpreter_adapter":{"path":INTERPRETER_ADAPTER,"blob":INTERPRETER_ADAPTER_PIN},
        "audit_helpers":AUDIT_HELPERS,
        "references":{"work_counts":COUNT_REF_PIN,"save":SAVE_REF_PIN},
        "runtime":RUNTIME,
        "resource_limits":limits,
        "head":os.environ.get("QA_HEAD_SHA"),
        "workflow_sha":os.environ.get("QA_WORKFLOW_SHA"),
        "stage1_accepted":False,
        "ticks":tick[0],
        "elapsed_seconds":elapsed,
        "trace_sha256":sha_file(trace_path),
        "physical_stream_sha256":route.hexdigest(),
        "event_counts":counts,
        "dispatch_schema":"qa31cy-dispatch-record-v1",
        "dispatch_count":dispatch_total[0],
        "nested_dispatch_count":nested_dispatch_total[0],
        "dispatch_counts":dispatch_counts,
        "k_rows":k_rows[0],
        "gate_events":all_gate_events,
        "output":output
    }
    with open(os.path.join(outdir,"input.txt"),"wb") as f:
        f.write(input_text)
    with open(os.path.join(outdir,"stdout.txt"),"wb") as f:
        f.write(" ".join(output)+"\n")
    with open(os.path.join(outdir,"candidate_receipt.json"),"wb") as f:
        f.write(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
    print("QA31CZ_CANDIDATE_CAPTURED",label,"ticks",tick[0],"elapsed",elapsed,
          "forced",expected_forced,"trace_sha",receipt["trace_sha256"])
    sys.stdout.flush()

def native_reference(path, input_text, role, outdir, ref_blob):
    os.makedirs(outdir) if not os.path.isdir(outdir) else None
    started=time.time()
    cmd=["timeout","--kill-after=2s","50s"]+COMMAND+[path]
    env=os.environ.copy()
    env.pop("BF98_TRACE_LOG",None)
    try:
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE,env=env)
        out,err=proc.communicate(input_text)
        exit_code=proc.returncode
    except Exception as exc:
        out=""
        err=str(exc)
        exit_code=127
    elapsed=time.time()-started
    receipt={"role":role,"path":path,"reference_blob":ref_blob,
             "input":input_text,"exit_code":exit_code,
             "timeout_seconds":50,"elapsed_seconds":elapsed,
             "stdout":out,"stderr_sha256":hashlib.sha256(err).hexdigest(),
             "output":out.split()}
    base=os.path.join(outdir,role)
    with open(base+".input.txt","wb") as f:
        f.write(input_text)
    with open(base+".stdout.txt","wb") as f:
        f.write(out)
    with open(base+".stderr.txt","wb") as f:
        f.write(err)
    with open(base+".receipt.json","wb") as f:
        f.write(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
    return receipt

def run_all(outdir,runtime):
    limits=resource_limits()
    selftest()
    verify_pins(runtime)
    os.makedirs(outdir) if not os.path.isdir(outdir) else None
    candidates_dir=os.path.join(outdir,"candidates")
    refs_dir=os.path.join(outdir,"references")
    os.makedirs(candidates_dir) if not os.path.isdir(candidates_dir) else None
    os.makedirs(refs_dir) if not os.path.isdir(refs_dir) else None
    candidate_exits={}
    candidate_receipts={}
    for case in CASES:
        cdir=os.path.join(candidates_dir,case["label"])
        os.makedirs(cdir) if not os.path.isdir(cdir) else None
        log_path=os.path.join(cdir,"candidate.log")
        with open(log_path,"wb") as log:
            cmd=["timeout","--kill-after=5s","220s",sys.executable,
                 os.path.abspath(__file__),"--candidate",case["label"],
                 "--outdir",cdir,"--runtime",runtime]
            try:
                proc=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT)
                rc=proc.wait()
            except Exception as exc:
                log.write(("candidate launcher exception: "+str(exc)+"\\n").encode("utf-8"))
                rc=127
        candidate_exits[case["label"]]=rc
        if rc==0:
            with open(os.path.join(cdir,"candidate_receipt.json"),"rb") as f:
                candidate_receipts[case["label"]]=json.load(f)

    reference_receipts=[]
    reference_exits=[]
    expected={}
    healthy_outputs={}
    for sign_label, fields, increments in (
        ("positive",(0,909909,0,808808),[17,0,1700,17000,0,1700000]),
        ("negative",(1,909909,1,808808),[-17,0,-1700,-17000,0,-1700000])
    ):
        day=" ".join(map(str,fields))+"\n"
        base=sign_label+"_healthy"
        refs=[]
        refs.append(native_reference(REF_COUNTS,day,base+"_counts",refs_dir,COUNT_REF_PIN))
        refs.append(native_reference(REF_SAVE,"%s %s\n"%(fields[0],fields[1]),
                                    base+"_save_c",refs_dir,SAVE_REF_PIN))
        refs.append(native_reference(REF_SAVE,"%s %s\n"%(fields[2],fields[3]),
                                    base+"_save_t",refs_dir,SAVE_REF_PIN))
        healthy=None
        if all(r["exit_code"]==0 for r in refs):
            healthy=refs[0]["output"]+refs[1]["output"]+refs[2]["output"]
            if len(healthy)==7:
                expected[base]=healthy
                healthy_outputs[sign_label]=healthy
            else:
                expected[base]=None
        else:
            expected[base]=None
        reference_receipts.extend(refs)
        reference_exits.extend([r["exit_code"] for r in refs])

        z=sum(increments[i] for i in force_indices(MASK))
        counter_fields=signed_fields(fields,z)
        forced_ref=native_reference(REF_COUNTS,
            " ".join(map(str,counter_fields))+"\n",
            sign_label+"_forced_mask33_counts",refs_dir,COUNT_REF_PIN)
        if forced_ref["exit_code"]==0 and healthy is not None and len(forced_ref["output"])==5:
            forced_expected=forced_ref["output"]+healthy[5:]
            if len(forced_expected)==7:
                expected[sign_label+"_forced_mask33"]=forced_expected
            else:
                expected[sign_label+"_forced_mask33"]=None
        else:
            expected[sign_label+"_forced_mask33"]=None
        reference_receipts.append(forced_ref)
        reference_exits.append(forced_ref["exit_code"])

    need(len(reference_receipts)==8,"exactly eight Native reference invocations")
    comparison={}
    all_ok=all(rc==0 for rc in candidate_exits.values()) and all(rc==0 for rc in reference_exits)
    for case in CASES:
        label=case["label"]
        if label not in candidate_receipts:
            all_ok=False
            comparison[label]={"status":"CANDIDATE_NOT_COMPLETED"}
            continue
        got=candidate_receipts[label]["output"]
        want=expected.get(label)
        if want is None:
            comparison[label]={"output":got,"status":"REFERENCE_NOT_COMPLETED"}
            all_ok=False
        else:
            same=got==want
            comparison[label]={"output":got,"expected":want,"equal":same}
            if not same:
                all_ok=False
    for sign_label in ("positive","negative"):
        healthy=expected.get(sign_label+"_healthy")
        forced=expected.get(sign_label+"_forced_mask33")
        if healthy is None or forced is None:
            all_ok=False
            comparison[sign_label+"_causal_delta"]={"status":"REFERENCE_NOT_COMPLETED"}
        else:
            selected=CASES[1] if sign_label=="positive" else CASES[3]
            z=sum(selected["increments"][i] for i in force_indices(selected["mask"]))
            delta=[int(forced[i])-int(healthy[i]) for i in range(7)]
            wanted=[-2*z,-2*z,0,-4*z,0,0,0]
            if delta!=wanted or forced[5:]!=healthy[5:]:
                all_ok=False
            comparison[sign_label+"_causal_delta"]={"delta":delta,"expected_delta":wanted,
                                                    "save_unchanged":forced[5:]==healthy[5:]}

    summary={
        "schema":"qa31cz-sixth-digit-run-summary-v1",
        "project_id":"PC-BRANCH-BEFUNGE98-KYRGYZ",
        "head":os.environ.get("QA_HEAD_SHA"),
        "workflow_sha":os.environ.get("QA_WORKFLOW_SHA"),
        "source":ACTIVE_PIN,"runtime":RUNTIME,"resource_limits":limits,
        "helper":HELPER_PIN,"interpreter_adapter":{"path":INTERPRETER_ADAPTER,"blob":INTERPRETER_ADAPTER_PIN},
        "audit_helpers":AUDIT_HELPERS,
        "candidate_runs":4,"candidate_exit_codes":candidate_exits,
        "reference_invocations":len(reference_receipts),
        "reference_exit_codes":reference_exits,
        "references":reference_receipts,
        "candidate_receipts":candidate_receipts,
        "expected_outputs":expected,
        "comparisons":comparison,
        "stage1_accepted":False,
        "overall_pass":bool(all_ok)
    }
    with open(os.path.join(outdir,"reference_receipts.json"),"wb") as f:
        f.write(json.dumps(reference_receipts,sort_keys=True,indent=2)+"\n")
    with open(os.path.join(outdir,"run_summary.json"),"wb") as f:
        f.write(json.dumps(summary,sort_keys=True,indent=2)+"\n")
    with open(os.path.join(outdir,"exit_codes.txt"),"wb") as f:
        for label,rc in candidate_exits.items():
            f.write(("candidate %s %d\n"%(label,rc)).encode("ascii"))
        for i,rc in enumerate(reference_exits):
            f.write(("reference %02d %d\n"%(i,rc)).encode("ascii"))
    print("QA31CZ_RUN_SUMMARY",json.dumps({"candidate_exits":candidate_exits,
          "reference_count":len(reference_receipts),"overall_pass":bool(all_ok)},sort_keys=True))
    sys.stdout.flush()
    if not all_ok:
        raise SystemExit(1)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--selftest",action="store_true")
    parser.add_argument("--candidate")
    parser.add_argument("--outdir")
    parser.add_argument("--runtime")
    parser.add_argument("--run-all",action="store_true")
    args=parser.parse_args()
    if args.selftest:
        selftest()
        return
    if args.candidate:
        case=next((c for c in CASES if c["label"]==args.candidate),None)
        need(case is not None,"unknown candidate")
        run_candidate(case,args.outdir,args.runtime)
        return
    if args.run_all:
        run_all(args.outdir,args.runtime)
        return
    parser.error("choose --selftest, --candidate, or --run-all")

if __name__=="__main__":
    main()
