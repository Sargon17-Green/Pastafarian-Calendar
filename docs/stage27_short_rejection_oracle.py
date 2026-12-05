#!/usr/bin/env python3
"""Independent Python-integer oracle for O(1) production short rejection."""
from __future__ import annotations
import csv
import json
import sys
from pathlib import Path
from stage23_order_at46_patch_oracle import order_from_drop, post_stir_trace, read_tsv, save

M=2**127-1
SAFE_NS=(1,7,M)
HIGH_N=M//2+1
INVALID_NS=(0,-1,M+1)
EXPECTED_MAX_K=85028982417459156745814465758609236204

def choose_short(first: int, step: int, n: int) -> tuple[int,int]:
    if n<=0 or n>M: raise ValueError("ERangeError")
    limit=(M//n)*n
    if first<=limit:
        return ((first-1)%n)+1,0
    k=(M-first+1) if step==1 else (first-limit)
    return (1 if step==1 else n),k

def verify(root: Path) -> dict[str,int|str]:
    stage20=root/"stage20-inputs"
    inputs=read_tsv(stage20/"oracle_inputs.tsv")
    canonical=read_tsv(stage20/"oracle_canonical.tsv")
    native=read_tsv(root/"native.tsv")
    invalid=read_tsv(root/"invalid.tsv")
    invalid_stream=read_tsv(root/"invalid-stream.tsv")
    if len(inputs)!=12 or len(canonical)!=72 or len(native)!=288 or len(invalid)!=216 or len(invalid_stream)!=2:
        raise SystemExit(f"shape mismatch: inputs={len(inputs)} canonical={len(canonical)} native={len(native)} invalid={len(invalid)} invalid_stream={len(invalid_stream)}")
    initial_by_scenario: dict[int,dict[int,int]]={}
    for row in canonical:
        initial_by_scenario.setdefault(int(row["scenario_id"]),{})[int(row["bowl_id"])]=int(row["normative_snapshot_final"])
    native_by_key={}
    for row in native:
        key=(int(row["scenario_id"]),int(row["bowl_id"]),row["kind"],int(row["n_index"]))
        if key in native_by_key: raise SystemExit(f"duplicate native key {key}")
        native_by_key[key]=row
    invalid_by_key={}
    for row in invalid:
        key=(int(row["scenario_id"]),int(row["bowl_id"]),int(row["n_index"]))
        if key in invalid_by_key: raise SystemExit(f"duplicate invalid key {key}")
        invalid_by_key[key]=row

    unexpected=streams=safe_differential=high_valid=invalid_production=invalid_legacy=0
    high_rejections=0; max_k=0; max_record=None
    expected_rows=[]
    for inp in inputs:
        sid=int(inp["scenario_id"])
        initial=initial_by_scenario.get(sid)
        if initial is None or set(initial)!=set(range(1,7)): raise SystemExit(f"missing canonical bowls for {sid}")
        final=post_stir_trace(initial)[0][-1]
        order=order_from_drop(int(inp["visible_drop_46"]))
        for bid in range(1,7):
            next_id=order[(order.index(bid)+1)%6]
            first=save((final[bid]+182)**2+179*final[next_id]+1)
            direction_number=save((first+195)**2+193*first+197*final[6])
            step=1 if direction_number%2 else -1
            streams+=1
            for n_index,n in enumerate(SAFE_NS,1):
                row=native_by_key.get((sid,bid,"SAFE",n_index))
                if row is None: unexpected+=1; continue
                expected,k=choose_short(first,step,n)
                checks=[
                    int(row["N"])==n,int(row["production_first"])==first,int(row["legacy_first"])==first,
                    int(row["production_step"])==step,int(row["legacy_step"])==step,
                    int(row["production_rank"])==expected,int(row["legacy_rank"])==expected
                ]
                if all(checks): safe_differential+=1
                else: unexpected+=sum(not c for c in checks)
                expected_rows.append({"scenario_id":str(sid),"bowl_id":str(bid),"kind":"SAFE","n_index":str(n_index),"N":str(n),"expected_rank":str(expected),"rejections":str(k)})
            row=native_by_key.get((sid,bid,"HIGH",4))
            if row is None: unexpected+=1
            else:
                expected,k=choose_short(first,step,HIGH_N)
                checks=[
                    int(row["N"])==HIGH_N,int(row["production_first"])==first,int(row["legacy_first"])==first,
                    int(row["production_step"])==step,int(row["legacy_step"])==step,
                    int(row["production_rank"])==expected,row["legacy_rank"]=="NOT_RUN"
                ]
                if all(checks): high_valid+=1
                else: unexpected+=sum(not c for c in checks)
                expected_rows.append({"scenario_id":str(sid),"bowl_id":str(bid),"kind":"HIGH","n_index":"4","N":str(HIGH_N),"expected_rank":str(expected),"rejections":str(k)})

            for n_index,n in enumerate(INVALID_NS,1):
                row=invalid_by_key.get((sid,bid,n_index))
                if row is None or int(row["N"])!=n or row["production_exception"]!="ERangeError" or row["legacy_exception"]!="ERangeError":
                    unexpected+=1
                else:
                    invalid_production+=1; invalid_legacy+=1

            _,k_high=choose_short(first,step,HIGH_N)
            if k_high>0: high_rejections+=1
            if k_high>max_k:
                max_k=k_high; max_record=(sid,bid,first,step,k_high)

    if [r["exception"] for r in invalid_stream] != ["ERangeError","ERangeError"]:
        unexpected+=1
    if (streams,safe_differential,high_valid,invalid_production,invalid_legacy)!=(72,216,72,216,216):
        unexpected+=1
    if (high_rejections,max_k)!=(37,EXPECTED_MAX_K):
        unexpected+=1
    if max_record!=(9,3,85112201043010074985872837957274869524,1,EXPECTED_MAX_K):
        unexpected+=1

    with (root/"expected.tsv").open("w",encoding="utf-8",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=["scenario_id","bowl_id","kind","n_index","N","expected_rank","rejections"],delimiter="\t",lineterminator="\n")
        writer.writeheader(); writer.writerows(expected_rows)
    summary={
        "stage":"Stage27/PATCH13_SHORT_REJECTION",
        "streams":streams,"safe_queries":216,"safe_differential":safe_differential,
        "high_n_queries":72,"high_n_valid":high_valid,"high_n_rejections_legacy":high_rejections,
        "max_legacy_K":str(max_k),"invalid_production":invalid_production,
        "invalid_legacy":invalid_legacy,"invalid_stream":"2/2","unexpected":unexpected,
        "acceptance":"STAGE27_LEGACY_RETAINED_AND_FULL_REGRESSION_GREEN"
    }
    (root/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    line=(f"streams=72 safe_queries=216 safe_differential={safe_differential}/216 "
          f"high_n_queries=72 high_n_valid={high_valid}/72 legacy_high_n_rejections={high_rejections}/72 "
          f"max_legacy_K={max_k} invalid_production={invalid_production}/216 "
          f"invalid_legacy={invalid_legacy}/216 invalid_stream=2/2 unexpected={unexpected}")
    (root/"summary.txt").write_text(line+"\n",encoding="utf-8")
    print(line)
    if unexpected: raise SystemExit(f"Stage27 verification failed: unexpected={unexpected}")
    return summary

if __name__=="__main__":
    if len(sys.argv)!=3 or sys.argv[1]!="verify":
        raise SystemExit("usage: stage27_short_rejection_oracle.py verify EVIDENCE_DIR")
    verify(Path(sys.argv[2]))
