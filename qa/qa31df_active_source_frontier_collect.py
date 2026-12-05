#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""QA31DF: complete the exact 17-case active-source frontier with 9 new traces."""
from __future__ import print_function
import argparse
import json
import os
import shutil
import sys

import qa31dd_eof_dispatch as base

PROJECT=base.PROJECT
BRANCH=base.BRANCH
PRIOR_DE_HEAD="0c2f065f2070a22d26e89c899987831531630c27"
PRIOR_DE_RUN=47506794346
PRIOR_DE_ARTIFACT=15926868795
PRIOR_DE_DIGEST="sha256:491f24802cf9bae0280ff334248ffb668b8d1e286742dd745b2edc46c0f1b6a6"
PRIOR_DA_RUN=47420387943
PRIOR_DA_ARTIFACT=15886606929
PRIOR_DA_DIGEST="sha256:9c88dbb305a9e08b05e2ff4454b402a98e943a72b6454a991136024c4175e082"
PRIOR_DA_MANIFEST_SHA="7a18c84567a6f7e136c136482b82796f902032c4166fa871c68639443cd7a340"
PRIOR_DA_REPLAY_SHA="2deb032c145572f39631e19f70214e4d6f4599a055f9626c738af9b3e4930496"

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
NEW_LABELS=[
 "zero_equal","foundation_cross","forward_short","reverse_short",
 "positive_negative","negative_positive","invalid_zero_sign",
 "invalid_big_sign","invalid_target_zero_sign"
]

def raw_for(fields):
    return "%d %d %d %d\n" % fields

def sha_file(path):
    return base.sha_file(path)

def verify_sha_manifest(directory):
    path=os.path.join(directory,"SHA256SUMS")
    base.need(os.path.isfile(path),"prior QA31DE SHA256SUMS missing")
    count=0
    for line in base.read(path).splitlines():
        parts=line.split("  ",1)
        base.need(len(parts)==2,"malformed prior QA31DE SHA256SUMS")
        expected,name=parts
        name=name[2:] if name.startswith("./") else name
        target=os.path.join(directory,name)
        base.need(os.path.isfile(target) and sha_file(target)==expected,
                  "prior QA31DE file hash mismatch: "+name)
        count+=1
    base.need(count==160,"prior QA31DE SHA256SUMS member count")
    return count

def read_json(path):
    return base.load_json(path)

def verify_corpus():
    labels=[x[0] for x in CASES]
    base.need(len(labels)==17 and len(set(labels))==17,"17 labels unique")
    base.need(sum(1 for x in CASES if x[2])==14 and
              sum(1 for x in CASES if not x[2])==3,"14/3 case balance")
    base.need(len(REUSED)==8 and len(NEW_LABELS)==9,"8 reused + 9 new")
    base.need(set(REUSED).isdisjoint(set(NEW_LABELS)) and
              set(REUSED)|set(NEW_LABELS)==set(labels),"exact 17-case partition")
    raws=[raw_for(fields) for _,fields,_ in CASES]
    base.need(len(set(raws))==17,"17 raw inputs unique")
    for label,fields,valid in CASES:
        base.need((base.parse_valid_fields(raw_for(fields)) is not None)==valid,
                  "independent sign/field validity: "+label)

def verify_prior(prior_de,prior_da):
    verify_sha_manifest(prior_de)
    de=read_json(os.path.join(prior_de,"manifest.json"))
    base.need(de["schema"]=="qa31de-active-source-geometry-v1" and
              de["head"]==PRIOR_DE_HEAD and de["project_id"]==PROJECT and
              de["branch"]==BRANCH and de["source_git_blob"]==base.SOURCE_BLOB and
              de["source_sha256"]==base.SOURCE_SHA256 and
              de["runtime_sha256"]==base.RUNTIME_SHA256 and
              de["candidate_native_runs"]==9 and de["reference_invocations"]==24,
              "prior QA31DE manifest identity/pins")
    da_manifest_path=os.path.join(prior_da,"diverse_manifest.json")
    da_replay_path=os.path.join(prior_da,"native_diverse_independent_replay.json")
    base.need(sha_file(da_manifest_path)==PRIOR_DA_MANIFEST_SHA,
              "prior QA31DA diverse manifest SHA")
    base.need(sha_file(da_replay_path)==PRIOR_DA_REPLAY_SHA,
              "prior QA31DA reference replay SHA")
    da_manifest=read_json(da_manifest_path)
    replay=read_json(da_replay_path)
    base.need(da_manifest["schema"]=="befunge-stage1-diverse-native-v1",
              "prior QA31DA manifest schema")
    base.need(replay["schema"]=="befunge-stage1-diverse-independent-native-replay-v1" and
              replay["scope"]=="QA_ONLY_NOT_STAGE1_ACCEPTANCE" and
              replay["stage1_complete"] is False and
              replay["native_production_reexecutions"]==17 and
              replay["independent_native_reference_executions"]==42,
              "prior QA31DA replay scope/invocations")
    blobs=replay["source_git_blobs"]
    base.need(blobs["reference/work_counts.b98"]==base.COUNT_BLOB and
              blobs["reference/save.b98"]==base.SAVE_BLOB,
              "prior QA31DA reference source pins")
    base.need(len(da_manifest["cases"])==17 and len(replay["records"])==17,
              "prior QA31DA exact corpus/reference count")
    return de,da_manifest,replay

def ref_record_map(replay):
    result={}
    for record in replay["records"]:
        result[tuple(record["fields"])]=record
    return result

def verify_reused_references(prior_de,de,prior_label,fields,reference_output):
    case=next(x for x in de["cases"] if x["case"]==prior_label)
    base.need(case["valid"] is True and case["fields"]==list(fields),
              "reused QA31DE case fields: "+prior_label)
    base.need(case["expected_output"]==reference_output and
              case["candidate_output"]==reference_output,
              "reused QA31DE output/reference cross-check: "+prior_label)
    refs=case["reference_receipts"]
    base.need(len(refs)==3,"reused QA31DE three reference receipts")
    outputs=[]
    for ref in refs:
        path=os.path.join(prior_de,"references",ref["label"]+".receipt.json")
        receipt=read_json(path)
        base.need(receipt["role"]==ref["label"] and receipt["exit_code"]==0 and
                  receipt["reference_blob"]==ref["reference_blob"] and
                  receipt["raw_hex"]==ref["raw_hex"] and
                  receipt["output"]==ref["output"],
                  "reused QA31DE Native reference receipt: "+ref["label"])
        outputs.extend(receipt["output"])
    base.need(outputs==reference_output,"reused QA31DE concatenated references")

def copy_reused_case(prior_de,outdir,target_label,prior_label):
    source=os.path.join(prior_de,prior_label)
    target=os.path.join(outdir,target_label)
    if not os.path.isdir(target):
        os.makedirs(target)
    for name in ("input.txt","stdout.txt","trace.jsonl.gz"):
        shutil.copyfile(os.path.join(source,name),os.path.join(target,name))
    receipt=read_json(os.path.join(source,"candidate_receipt.json"))
    receipt["origin_case"]=prior_label
    receipt["origin_run_id"]=PRIOR_DE_RUN
    receipt["case"]=target_label
    base.write_json(os.path.join(target,"candidate_receipt.json"),receipt)
    return receipt

def collect(prior_de,prior_da,outdir,runtime):
    if not os.path.isdir(outdir): os.makedirs(outdir)
    bundle=os.path.join(outdir,"reference_bundle")
    if not os.path.isdir(bundle): os.makedirs(bundle)
    limits=base.resource_limits()
    source=base.verify_all_pins(runtime)
    static=base.static_contract(source)
    verify_corpus()
    de,da_manifest,replay=verify_prior(prior_de,prior_da)
    shutil.copyfile(os.path.join(prior_da,"diverse_manifest.json"),
                    os.path.join(bundle,"diverse_manifest.json"))
    shutil.copyfile(os.path.join(prior_da,"native_diverse_independent_replay.json"),
                    os.path.join(bundle,"native_diverse_independent_replay.json"))
    shutil.copyfile(os.path.join(prior_de,"manifest.json"),
                    os.path.join(bundle,"qa31de_manifest.json"))
    shutil.copyfile(os.path.join(prior_de,"SHA256SUMS"),
                    os.path.join(bundle,"qa31de_SHA256SUMS"))
    replay_by_fields=ref_record_map(replay)
    prior_de_cases={x["case"]:x for x in de["cases"]}
    manifest_cases=[]
    for label,fields,valid in CASES:
        record=replay_by_fields.get(tuple(fields))
        base.need(record is not None and record["valid"]==valid,
                  "prior independent reference record missing: "+label)
        reference_output=record["native_reference_output"]
        base.need(len(reference_output)==7 and
                  record["reference_native_runs"]==(3 if valid else 0),
                  "reference output shape/count: "+label)
        if valid:
            base.need(all(x.lstrip("-").isdigit() for x in reference_output),
                      "non-numeric reference output: "+label)
        else:
            base.need(reference_output==list(base.ERROR_OUTPUT),
                      "invalid input reference sentinel: "+label)

        if label in REUSED:
            prior_label=REUSED[label]
            receipt=copy_reused_case(prior_de,outdir,label,prior_label)
            verify_reused_references(prior_de,de,prior_label,fields,reference_output)
            origin="QA31DE_ACTIVE_SOURCE_ARTIFACT"
        else:
            raw=raw_for(fields)
            receipt=base.run_child(label,raw,outdir,runtime)
            origin="QA31DF_NEW_ACTIVE_SOURCE_NATIVE"
            base.need(receipt["output"]==reference_output,
                      "new active-source candidate/reference mismatch: "+label)
            print("QA31DF_NEW_CASE_PASS",label,"ticks",receipt["ticks"])
            sys.stdout.flush()

        raw=raw_for(fields)
        base.need(base.read(os.path.join(outdir,label,"input.txt"))==raw and
                  receipt["raw_hex"]==base.hex_text(raw),
                  "assembled case input bytes: "+label)
        base.need(receipt["source_git_blob"]==base.SOURCE_BLOB and
                  receipt["source_sha256"]==base.SOURCE_SHA256 and
                  receipt["runtime_sha256"]==base.RUNTIME_SHA256,
                  "assembled active-source/runtime pins: "+label)
        base.need(receipt["output"]==reference_output,
                  "assembled candidate output/reference mismatch: "+label)
        manifest_cases.append({
            "case":label,"fields":list(fields),"valid":valid,
            "raw_hex":base.hex_text(raw),
            "candidate_output":receipt["output"],
            "reference_output":reference_output,
            "reference_native_runs":record["reference_native_runs"],
            "candidate_trace_sha256":receipt["trace_sha256"],
            "candidate_ticks":receipt["ticks"],
            "candidate_head":receipt["head"],
            "candidate_origin":origin,
            "candidate_origin_run_id":PRIOR_DE_RUN if label in REUSED else int(os.environ.get("QA_RUN_ID","0"))
        })

    manifest={
        "schema":"qa31df-active-source-17-case-v1",
        "project_id":PROJECT,"branch":BRANCH,
        "head":os.environ.get("QA_HEAD_SHA"),
        "workflow_sha":os.environ.get("QA_WORKFLOW_SHA"),
        "source_git_blob":base.SOURCE_BLOB,"source_sha256":base.SOURCE_SHA256,
        "runtime_sha256":base.RUNTIME_SHA256,
        "count_reference_blob":base.COUNT_BLOB,"save_reference_blob":base.SAVE_BLOB,
        "prior_qa31de_run":PRIOR_DE_RUN,"prior_qa31de_artifact":PRIOR_DE_ARTIFACT,
        "prior_qa31de_digest":PRIOR_DE_DIGEST,
        "prior_qa31da_run":PRIOR_DA_RUN,"prior_qa31da_artifact":PRIOR_DA_ARTIFACT,
        "prior_qa31da_digest":PRIOR_DA_DIGEST,
        "prior_qa31da_manifest_sha256":PRIOR_DA_MANIFEST_SHA,
        "prior_qa31da_replay_sha256":PRIOR_DA_REPLAY_SHA,
        "resource_limits":limits,"static_decode":static,
        "candidate_native_runs_new":9,"candidate_native_runs_reused":8,
        "total_case_traces":17,"reference_invocations_reused":42,
        "reference_invocations_new":0,
        "cases":manifest_cases,"stage1_accepted":False,"status":"PASS"
    }
    base.write_json(os.path.join(outdir,"manifest.json"),manifest)
    summary={
        "schema":"qa31df-run-summary-v1","project_id":PROJECT,"branch":BRANCH,
        "head":manifest["head"],"status":"PASS",
        "candidate_native_runs_new":9,"candidate_native_runs_reused":8,
        "total_case_traces":17,"reference_invocations_reused":42,
        "reference_invocations_new":0,"valid_cases":14,"invalid_cases":3,
        "stage1_accepted":False
    }
    base.write_json(os.path.join(outdir,"run_summary.json"),summary)
    print("QA31DF_ACTIVE_SOURCE_17_CASE_CAPTURE_PASS new_candidates=9 reused_traces=8 references_reused=42")
    sys.stdout.flush()

def selftest():
    base.selftest()
    verify_corpus()
    print("QA31DF_SELFTEST_PASS exact 17-case roster; 8 reused + 9 new")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest",action="store_true")
    parser.add_argument("--collect",action="store_true")
    parser.add_argument("--prior-de",default="/prior_de")
    parser.add_argument("--prior-da",default="/prior_da")
    parser.add_argument("--outdir",default="/out")
    parser.add_argument("--runtime",default=base.RUNTIME_PATH)
    args=parser.parse_args()
    if args.selftest: selftest()
    elif args.collect: collect(args.prior_de,args.prior_da,args.outdir,args.runtime)
    else: parser.error("select --selftest or --collect")

if __name__=="__main__":
    main()
