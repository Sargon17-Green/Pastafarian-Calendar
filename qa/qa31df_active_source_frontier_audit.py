#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent Python 3 audit of the exact 17-case active-source frontier."""
import argparse
import collections
import hashlib
import json
import os
import sys

import qa31dd_eof_dispatch as base

PROJECT=base.PROJECT
BRANCH=base.BRANCH
PRIOR_DE_HEAD="0c2f065f2070a22d26e89c899987831531630c27"
PRIOR_DE_RUN=47506794346
PRIOR_DE_ARTIFACT=15926868795
PRIOR_DE_DIGEST="sha256:491f24802cf9bae0280ff334248ffb668b8d1e286742dd745b2edc46c0f1b6a6"
PRIOR_DE_MANIFEST_SHA="418c70001d0810ac097f2be3dcb90451e34fbc6ba1a5de42c9f06d7a380604f8"
PRIOR_DE_SHA256SUMS_SHA="e667ebcdad03d67783e6aaa570d56833f57ce07b4f319d82f2b432282c32f7d4"
CAPTURE_HEAD="4cb56533b7c129f8d992fd3562a38d9c09ddb7c0"
CAPTURE_RUN=47515266012
CAPTURE_ARTIFACT=15929599297
CAPTURE_DIGEST="sha256:b924c70b6f1eb1ff3d0736e78017e2d593be851f3ec9a606e72317a714998a8f"
PRIOR_DA_RUN=47420387943
PRIOR_DA_ARTIFACT=15886606929
PRIOR_DA_DIGEST="sha256:9c88dbb305a9e08b05e2ff4454b402a98e943a72b6454a991136024c4175e082"
PRIOR_DA_MANIFEST_SHA="7a18c84567a6f7e136c136482b82796f902032c4166fa871c68639443cd7a340"
PRIOR_DA_REPLAY_SHA="2deb032c145572f39631e19f70214e4d6f4599a055f9626c738af9b3e4930496"
WATCHED="_|[]rwjk{}ut()"
STACK_STACK=("{" ,"}","u")
REQUIRED_EXECUTED="><^v[]rwx_|jk"

CASES=[
 ("zero_equal",(0,0,0,0),True),
 ("foundation_cross",(1,15055672,1,15055670),True),
 ("forward_short",(0,1,0,2),True),
 ("reverse_short",(0,2,0,1),True),
 ("mixed_small",(1,1,0,1),True),
 ("positive_negative",(0,123456789,1,987654321),True),
 ("negative_positive",(1,987654321,0,123456789),True),
 ("large_values",(0,170141183460469231731687303715884105728,
                  1,170141183460469231731687303715884105727),True),
 ("invalid_zero_sign",(1,0,0,0),False),
 ("invalid_big_sign",(2,10,0,10),False),
 ("epoch_forward_one",(0,0,0,1),True),
 ("epoch_reverse_one",(0,1,0,0),True),
 ("recent_anchor_equal",(0,2461319,0,2461319),True),
 ("recent_anchor_next",(0,2461319,0,2461320),True),
 ("foundation_neighbor_forward",(1,15055671,1,15055670),True),
 ("foundation_neighbor_reverse",(1,15055670,1,15055671),True),
 ("invalid_target_zero_sign",(0,0,1,0),False)
]

def need(ok,why):
    if not ok: raise AssertionError(why)

def raw_for(fields):
    return ("%d %d %d %d\n" % fields).encode("ascii")

REUSED={
 "mixed_small":"mixed_small",
 "large_values":"large_127_edge",
 "epoch_forward_one":"epoch_forward_one",
 "epoch_reverse_one":"epoch_reverse_one",
 "recent_anchor_equal":"recent_anchor_equal",
 "recent_anchor_next":"recent_anchor_next",
 "foundation_neighbor_forward":"foundation_neighbor_forward",
 "foundation_neighbor_reverse":"foundation_neighbor_reverse"
}

def same_roster_fields(json_fields, contract_fields):
    # JSON arrays decode as lists; CASES deliberately stores immutable tuples.
    return (isinstance(json_fields, list) and
            all(type(value) is int for value in json_fields) and
            json_fields == list(contract_fields))


def verify_qa31de_reused_subset(run_dir):
    bundle=os.path.join(run_dir,"reference_bundle")
    sums_path=os.path.join(bundle,"qa31de_SHA256SUMS")
    need(base.sha_file(sums_path)==PRIOR_DE_SHA256SUMS_SHA,
         "QA31DE copied SHA256SUMS file pin")
    entries={}
    for line in base.read(sums_path).decode("ascii").splitlines():
        expected,name=line.split("  ",1)
        if name.startswith("./"): name=name[2:]
        need(name not in entries,"duplicate QA31DE SHA256SUMS path: "+name)
        entries[name]=expected
    need(len(entries)==160,"QA31DE SHA256SUMS entry count")
    manifest_path=os.path.join(bundle,"qa31de_manifest.json")
    need(entries.get("manifest.json")==PRIOR_DE_MANIFEST_SHA and
         base.sha_file(manifest_path)==PRIOR_DE_MANIFEST_SHA,
         "QA31DE copied manifest SHA")
    verified=0
    for target,origin in REUSED.items():
        for filename in ("input.txt","stdout.txt","trace.jsonl.gz"):
            relative=origin+"/"+filename
            expected=entries.get(relative)
            path=os.path.join(run_dir,target,filename)
            need(expected is not None and os.path.isfile(path) and
                 base.sha_file(path)==expected,
                 "QA31DE reused file SHA: "+relative)
            verified+=1
    need(verified==24,"QA31DE reused subset file count")
    metadata=base.load_json(os.path.join(run_dir,"qa31de-artifact-metadata.json"))
    need(metadata["id"]==PRIOR_DE_ARTIFACT and
         metadata["digest"]==PRIOR_DE_DIGEST and metadata["expired"] is False and
         metadata["workflow_run"]["id"]==PRIOR_DE_RUN and
         metadata["workflow_run"]["head_sha"]==PRIOR_DE_HEAD,
         "QA31DE artifact metadata identity")

def verify_reference_bundle(run_dir):
    bundle=os.path.join(run_dir,"reference_bundle")
    dm=os.path.join(bundle,"diverse_manifest.json")
    rp=os.path.join(bundle,"native_diverse_independent_replay.json")
    need(base.sha_file(dm)==PRIOR_DA_MANIFEST_SHA and
         base.sha_file(rp)==PRIOR_DA_REPLAY_SHA,
         "QA31DA reference bundle hashes")
    replay=base.load_json(rp)
    metadata=base.load_json(os.path.join(run_dir,"qa31da-artifact-metadata.json"))
    need(metadata["id"]==PRIOR_DA_ARTIFACT and
         metadata["digest"]==PRIOR_DA_DIGEST and metadata["expired"] is False and
         metadata["workflow_run"]["id"]==PRIOR_DA_RUN,
         "QA31DA artifact metadata identity")
    need(replay["schema"]=="befunge-stage1-diverse-independent-native-replay-v1" and
         replay["scope"]=="QA_ONLY_NOT_STAGE1_ACCEPTANCE" and
         replay["stage1_complete"] is False and
         replay["native_production_reexecutions"]==17 and
         replay["independent_native_reference_executions"]==42,
         "QA31DA reference replay scope")
    blobs=replay["source_git_blobs"]
    need(blobs["reference/work_counts.b98"]==base.COUNT_BLOB and
         blobs["reference/save.b98"]==base.SAVE_BLOB,
         "QA31DA reference blobs")
    return replay

def analyze_trace(rows,source_lines):
    changed={}
    latest_written={}
    write_history=[]
    visits=collections.Counter()
    incoming=collections.defaultdict(set)
    outgoing=collections.defaultdict(set)
    edges=collections.Counter()
    arith_points=set()
    arith_edges=set()
    arithmetic_opcodes=collections.Counter()
    arithmetic_steps=0
    handoff=False
    previous_step=None
    executed_written=0
    executed_changed=0
    direction_by_position=collections.defaultdict(set)
    for row in rows:
        pre=row["pre"]
        point=tuple(pre["pos"])
        delta=tuple(pre["delta"])
        was_string=pre["string"]
        if point in latest_written:
            index=latest_written.pop(point)
            record=write_history[index]
            record["later_executed_tick"]=row["tick"]
            executed_written+=1
            if record["before"]!=record["after"]:
                executed_changed+=1
        visits[point]+=1
        direction_by_position[point].add(delta)
        if not handoff and point==(5,0) and delta==(1,0):
            handoff=True
        if handoff:
            arithmetic_steps+=1
            arith_points.add(point)
            if not was_string:
                arithmetic_opcodes[chr(int(row["raw"]))]+=1
        if previous_step is not None:
            prev_point,prev_handoff=previous_step
            edges[(prev_point,point)]+=1
            incoming[point].add(prev_point)
            outgoing[prev_point].add(point)
            if prev_handoff and handoff:
                arith_edges.add((prev_point,point))
        previous_step=(point,handoff)
        if not was_string and int(row["raw"])==ord("p") and row["pg"] is not None:
            pg=row["pg"]
            target=tuple(pg["xy"])
            if target in latest_written:
                write_history[latest_written[target]]["overwritten_before_execution"]=True
            latest_written[target]=len(write_history)
            x,y=target
            source_byte=32
            if 0<=y<len(source_lines) and 0<=x<len(source_lines[y]):
                source_byte=ord(source_lines[y][x])
            write_history.append({
                "tick":row["tick"],"target":list(target),
                "before":pg["before"],"after":pg["after"],
                "source_byte":source_byte,
                "later_executed_tick":None,
                "overwritten_before_execution":False
            })
            changed[target]=pg["after"]
    intersections={p for p in visits
                   if len(incoming[p])>=2 and len(outgoing[p])>=2}
    fingerprints=(arithmetic_steps,len(arith_points))
    return {
        "arithmetic_steps":arithmetic_steps,
        "arithmetic_unique_coordinates":len(arith_points),
        "arithmetic_opcodes":arithmetic_opcodes,
        "arithmetic_edges":arith_edges,
        "graph_merge_and_fork_nodes":len(intersections),
        "executed_gate_writes":executed_written,
        "executed_content_changing_gate_writes":executed_changed,
        "unique_coordinates":len(visits),
        "unique_directed_edges":len(edges),
        "unique_directions":len(set(d for values in direction_by_position.values() for d in values)),
        "route_fingerprint":fingerprints,
        "write_history":write_history
    }

def audit(run_dir,source_path,runtime_path,head):
    source=base.read(source_path)
    base.verify_source_pins(source)
    need(base.sha_file(runtime_path)==base.RUNTIME_SHA256,"runtime pin")
    source_lines=source.decode("ascii").splitlines()
    manifest=base.load_json(os.path.join(run_dir,"manifest.json"))
    summary=base.load_json(os.path.join(run_dir,"run_summary.json"))
    need(head==CAPTURE_HEAD,"audit HEAD does not match pinned capture HEAD")
    capture_meta=base.load_json(os.path.join(run_dir,"QA31DF_CAPTURE_ARTIFACT_METADATA.json"))
    need(capture_meta["id"]==CAPTURE_ARTIFACT and
         capture_meta["digest"]==CAPTURE_DIGEST and
         capture_meta["expired"] is False and
         capture_meta["workflow_run"]["id"]==CAPTURE_RUN and
         capture_meta["workflow_run"]["head_sha"]==CAPTURE_HEAD,
         "QA31DF Native-capture artifact metadata identity")
    need(manifest["schema"]=="qa31df-active-source-17-case-v1" and
         manifest["project_id"]==PROJECT and manifest["branch"]==BRANCH and
         manifest["head"]==head and manifest["status"]=="PASS",
         "QA31DF manifest identity")
    need(manifest["source_git_blob"]==base.SOURCE_BLOB and
         manifest["source_sha256"]==base.SOURCE_SHA256 and
         manifest["runtime_sha256"]==base.RUNTIME_SHA256 and
         manifest["count_reference_blob"]==base.COUNT_BLOB and
         manifest["save_reference_blob"]==base.SAVE_BLOB,
         "QA31DF source/reference pins")
    need(summary["head"]==head and summary["status"]=="PASS" and
         summary["candidate_native_runs_new"]==9 and
         summary["candidate_native_runs_reused"]==8 and
         summary["total_case_traces"]==17 and
         summary["reference_invocations_reused"]==42 and
         summary["reference_invocations_new"]==0 and
         summary["valid_cases"]==14 and summary["invalid_cases"]==3 and
         summary["stage1_accepted"] is False,
         "QA31DF run summary boundary")
    need(manifest["candidate_native_runs_new"]==9 and
         manifest["candidate_native_runs_reused"]==8 and
         manifest["total_case_traces"]==17 and
         manifest["reference_invocations_reused"]==42 and
         manifest["reference_invocations_new"]==0,
         "QA31DF invocation accounting")
    replay=verify_reference_bundle(run_dir)
    replay_by_fields={tuple(r["fields"]):r for r in replay["records"]}
    need(len(replay_by_fields)==17,"QA31DA reference record roster")

    prior_de_manifest=base.load_json(os.path.join(run_dir,"reference_bundle","qa31de_manifest.json"))
    need(prior_de_manifest["head"]==PRIOR_DE_HEAD and
         prior_de_manifest["source_git_blob"]==base.SOURCE_BLOB and
         prior_de_manifest["source_sha256"]==base.SOURCE_SHA256,
         "QA31DE prior source/head pins")
    verify_qa31de_reused_subset(run_dir)
    prior_de_cases={x["case"]:x for x in prior_de_manifest["cases"]}
    need(len(prior_de_cases)==9 and len(REUSED)==8,
         "QA31DE reused manifest case roster")

    expected=[(label,list(fields),valid) for label,fields,valid in CASES]
    actual=[(c["case"],c["fields"],c["valid"]) for c in manifest["cases"]]
    need(actual==expected,"QA31DF exact 17-case roster")
    need(len(set(c["raw_hex"] for c in manifest["cases"]))==17,
         "QA31DF raw input uniqueness")

    cross_out=collections.defaultdict(set)
    cross_in=collections.defaultdict(set)
    opcode_totals={key:0 for key in WATCHED}
    required_totals=collections.Counter()
    fingerprints=set()
    coverage=[]
    total_steps=0
    all_write_history=[]
    for label,fields,valid in CASES:
        item=next(c for c in manifest["cases"] if c["case"]==label)
        raw=raw_for(fields)
        case_dir=os.path.join(run_dir,label)
        need(base.read(os.path.join(case_dir,"input.txt"))==raw and
             item["raw_hex"]==base.hex_text(raw),
             label+": exact input bytes")
        receipt=base.load_json(os.path.join(case_dir,"candidate_receipt.json"))
        need(receipt["case"]==label and receipt["raw_hex"]==base.hex_text(raw) and
             receipt["source_git_blob"]==base.SOURCE_BLOB and
             receipt["source_sha256"]==base.SOURCE_SHA256 and
             receipt["runtime_sha256"]==base.RUNTIME_SHA256,
             label+": candidate receipt/source pins")
        if item["candidate_origin"]=="QA31DE_ACTIVE_SOURCE_ARTIFACT":
            origin=REUSED.get(label)
            prior_case=prior_de_cases.get(origin)
            need(origin is not None and
                 item["candidate_origin_run_id"]==PRIOR_DE_RUN and
                 receipt["head"]==PRIOR_DE_HEAD and
                 receipt["origin_run_id"]==PRIOR_DE_RUN and
                 receipt["origin_case"]==origin,
                 label+": exact reused QA31DE provenance")
            need(prior_case is not None and prior_case["valid"] is True and
                 prior_case["trace_sha256"]==receipt["trace_sha256"] and
                 prior_case["candidate_output"]==receipt["output"]==item["candidate_output"] and
                 same_roster_fields(prior_case["fields"],fields) and
                 prior_case["raw_hex"]==item["raw_hex"],
                 label+": QA31DE original manifest/receipt parity")
        else:
            need(item["candidate_origin"]=="QA31DF_NEW_ACTIVE_SOURCE_NATIVE" and
                 item["candidate_origin_run_id"]==CAPTURE_RUN and
                 receipt["head"]==head and
                 receipt["workflow_sha"]==head and
                 receipt["branch"]==BRANCH,
                 label+": new QA31DF capture provenance")
        need(receipt["trace_sha256"]==item["candidate_trace_sha256"] and
             receipt["output"]==item["candidate_output"]==item["reference_output"],
             label+": output/trace manifest match")
        ref=replay_by_fields.get(tuple(fields))
        need(ref is not None and ref["valid"]==valid and
             ref["native_reference_output"]==item["reference_output"] and
             ref["reference_native_runs"]==item["reference_native_runs"],
             label+": reused independent reference record")
        if valid:
            need(len(item["reference_output"])==7 and
                 item["reference_native_runs"]==3,
                 label+": seven-field reference output")
        else:
            need(item["reference_output"]==list(base.ERROR_OUTPUT) and
                 item["reference_native_runs"]==0,
                 label+": invalid sentinel")
        trace_path=os.path.join(case_dir,"trace.jsonl.gz")
        trace_audit=base.audit_trace(source,trace_path,receipt,label)
        rows=base.read_trace_rows(trace_path)
        stats=analyze_trace(rows,source_lines)
        need(stats["arithmetic_steps"]>1000,
             label+": insufficient arithmetic path after exact handoff")
        op=stats["arithmetic_opcodes"]
        need(op.get("x",0)>30 and op.get("p",0)>1 and op.get("g",0)>1,
             label+": arithmetic p/g/x participation")
        need(stats["executed_content_changing_gate_writes"]>=2,
             label+": changed executable code not later re-executed")
        for key in WATCHED:
            opcode_totals[key]+=op.get(key,0)
        for key in REQUIRED_EXECUTED:
            required_totals[key]+=op.get(key,0)
        fingerprints.add(stats["route_fingerprint"])
        for a,b in stats["arithmetic_edges"]:
            cross_out[a].add(b)
            cross_in[b].add(a)
        all_write_history.extend(
            [{"case":label} | w for w in stats["write_history"]
             if w["later_executed_tick"] is not None and
             w["before"]!=w["after"]]
        )
        coverage.append({
            "case":label,"valid":valid,
            "candidate_origin":item["candidate_origin"],
            "candidate_origin_run_id":item["candidate_origin_run_id"],
            "native_trace_sha256":receipt["trace_sha256"],
            "arithmetic_steps":stats["arithmetic_steps"],
            "unique_executed_cells":stats["arithmetic_unique_coordinates"],
            "executed_write_then_reexecuted_gate":stats["executed_gate_writes"],
            "changed_executable_gate_reexecutions":stats["executed_content_changing_gate_writes"],
            "executed_p":op.get("p",0),"executed_g":op.get("g",0),
            "executed_x":op.get("x",0),
            "graph_merge_and_fork_nodes":stats["graph_merge_and_fork_nodes"],
            "unproven_advanced_opcode_execution":{c:op.get(c,0) for c in WATCHED},
            "trace_audit":trace_audit
        })
        total_steps+=len(rows)

    forks={p for p,targets in cross_out.items() if len(targets)>1}
    joins={p for p,sources in cross_in.items() if len(sources)>1}
    dual=forks & joins
    observed_dual_cases=sum(1 for c in coverage if c["graph_merge_and_fork_nodes"]>=1)
    required_missing=[op for op in REQUIRED_EXECUTED if required_totals.get(op,0)==0]
    thresholds={
      "exact_17_case_corpus":len(coverage)==17,
      "valid_invalid_balance_14_3":sum(c["valid"] for c in coverage)==14 and sum(not c["valid"] for c in coverage)==3,
      "per_case_changed_executable_gate_reexecutions_ge_2":all(c["changed_executable_gate_reexecutions"]>=2 for c in coverage),
      "per_case_arithmetic_p_g_x":all(c["executed_p"]>1 and c["executed_g"]>1 and c["executed_x"]>30 for c in coverage),
      "cross_input_arithmetic_forks_ge_4":len(forks)>=4,
      "cross_input_arithmetic_joins_ge_3":len(joins)>=3,
      "cross_input_dual_nodes_1_to_min":1<=len(dual)<=min(len(forks),len(joins)),
      "single_run_dual_node_cases_ge_11":observed_dual_cases>=11,
      "arithmetic_r_ge_11":opcode_totals.get("r",0)>=11,
      "arithmetic_w_ge_17_and_underscore_ge_7":opcode_totals.get("w",0)>=17 and opcode_totals.get("_",0)>=7,
      "stack_stack_each_ge_10":all(opcode_totals.get(op,0)>=10 for op in STACK_STACK),
      "control_opcodes_brackets_bar_j_k":all(opcode_totals.get(op,0)>0 for op in ("[","]","|","j","k")),
      "distinct_route_fingerprints_ge_3":len(fingerprints)>=3
    }
    frontier_pass=all(thresholds.values())
    frontier={
      "schema":"befunge-stage1-active-source-native-executed-spaghetti-frontier-v1",
      "native_case_count":17,
      "proof_origin":"audited actual PyFunge JSONL step/p/g traces from active src/work_counts.b98",
      "cross_input_arithmetic_forks":len(forks),
      "cross_input_arithmetic_joins":len(joins),
      "dual_merge_and_fork_nodes":len(dual),
      "single_run_cases_with_dual_nodes":observed_dual_cases,
      "route_fingerprints":len(fingerprints),
      "advanced_executed_opcode_totals":opcode_totals,
      "missing_watched_advanced_control_operators":required_missing,
      "unproven_deferred_features":{
        "stack_stack_missing_executed":[op for op in STACK_STACK if opcode_totals.get(op,0)==0],
        "native_concurrency_unproven":["t"] if opcode_totals.get("t",0)==0 else [],
        "fingerprints_unavailable_under_disable_fprint":["(",")"]
      },
      "thresholds":thresholds,
      "frontier_measured_pass":frontier_pass,
      "current_geometry_gate":"OPEN",
      "reason":"Deeper spaghetti entanglement and complete Stage-1 functional/geometric acceptance remain unproved",
      "current_functional_gate":"NOT_INFERRED_FROM_GEOMETRY",
      "last_completed_stage":"UNCHANGED_0",
      "stage1_accepted":False
    }
    report={
      "schema":"qa31df-active-source-17-case-independent-audit-v1",
      "project_id":PROJECT,"branch":BRANCH,"head":head,"status":"PASS",
      "active_source_finite_trace_audit_pass":True,
      "native_spaghetti_frontier_measured_pass":frontier_pass,
      "full_functional_qa_pass":False,
      "geometric_spaghetti_qa_pass":False,
      "stage1_accepted":False,
      "candidate_native_runs_new":9,"candidate_native_runs_reused":8,
      "total_case_traces":17,"reference_invocations_reused":42,
      "reference_invocations_new":0,"total_trace_steps":total_steps,
      "coverage":coverage,
      "watched_advanced_opcode_execution_totals":opcode_totals,
      "cross_input_arithmetic_forks":len(forks),
      "cross_input_arithmetic_joins":len(joins),
      "cross_input_arithmetic_dual_nodes":len(dual),
      "route_fingerprints":len(fingerprints),
      "frontier_thresholds":thresholds
    }
    base.write_json(os.path.join(run_dir,"active_source_17_case_geometry_audit.json"),report)
    base.write_json(os.path.join(run_dir,"native_spaghetti_frontier.json"),frontier)
    print("NATIVE_SPAGHETTI_FRONTIER_MEASURED_PASS" if frontier_pass else "NATIVE_SPAGHETTI_FRONTIER_MEASURED_OPEN",
          "cases",len(coverage),"forks",len(forks),"joins",len(joins),
          "dual",len(dual),"dual_cases",observed_dual_cases,
          "fingerprints",len(fingerprints),"missing",",".join(required_missing) or "NONE")
    print("GEOMETRIC_SPAGHETTI_QA_PASS=NO; evidence only, no automatic acceptance")
    print(json.dumps({"thresholds":thresholds,"opcode_totals":opcode_totals},sort_keys=True))
    return report,frontier

def selftest():
    roster=(1,1,0,1)
    need(same_roster_fields(json.loads("[1,1,0,1]"),roster), "JSON roster parity")
    for wrong in ([1,0,1,1], [1,1,0], [True,1,0,1], [1.0,1,0,1], roster):
        need(not same_roster_fields(wrong,roster), "hostile roster accepted")
    rows=[
      {"tick":1,"pre":{"pos":[5,0],"delta":[1,0],"string":False},"raw":ord(">"),
       "stack":[],"pg":None,"post":{"pos":[6,0]}},
      {"tick":2,"pre":{"pos":[6,0],"delta":[1,0],"string":False},"raw":ord("p"),
       "stack":[],"pg":{"xy":[1,1],"before":32,"after":118},"post":{"pos":[7,0]}},
      {"tick":3,"pre":{"pos":[1,1],"delta":[0,1],"string":False},"raw":ord("v"),
       "stack":[],"pg":None,"post":{"pos":[1,2]}}
    ]
    stats=analyze_trace(rows,["    ","    "])
    need(stats["arithmetic_steps"]==3 and
         stats["executed_content_changing_gate_writes"]==1 and
         stats["arithmetic_opcodes"].get("p")==1,
         "QA31DF geometry self-test")
    print("QA31DF_AUDITOR_SELFTEST_PASS")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest",action="store_true")
    parser.add_argument("--audit",action="store_true")
    parser.add_argument("--run-dir",default="/out")
    parser.add_argument("--source",default="src/work_counts.b98")
    parser.add_argument("--runtime",default="/tmp/pyfunge-0.5rc2.tar.gz")
    parser.add_argument("--head",default="")
    args=parser.parse_args()
    if args.selftest: selftest()
    elif args.audit: audit(args.run_dir,args.source,args.runtime,args.head)
    else: parser.error("select --selftest or --audit")

if __name__=="__main__":
    main()
