#!/usr/bin/env python3
"""Independent Python-integer discovery oracle for the legacy short rejection path."""
from __future__ import annotations
import csv
import json
import sys
from pathlib import Path
from stage23_order_at46_patch_oracle import order_from_drop, post_stir_trace, read_tsv, save

M=2**127-1
SAFE_NS=(1,7,M)
INVALID_NS=(0,-1,M+1)
HIGH_N=M//2+1
EXPECTED_TIMEOUT_K=85028982417459156745814465758609236204

def answer_at(first: int, step: int, k: int) -> int:
    return ((first-1+k*step)%M)+1

def choose_rank_short(first: int, step: int, n: int) -> tuple[int,int]:
    if n<=0 or n>M:
        raise ValueError("ERangeError")
    limit=(M//n)*n
    k=0
    x=answer_at(first,step,k)
    while x>limit:
        k+=1
        x=answer_at(first,step,k)
    return ((x-1)%n)+1,k

def verify(root: Path) -> dict[str,int|str]:
    stage20=root/"stage20-inputs"
    inputs=read_tsv(stage20/"oracle_inputs.tsv")
    canonical=read_tsv(stage20/"oracle_canonical.tsv")
    native=read_tsv(root/"native.tsv")
    invalid=read_tsv(root/"invalid.tsv")
    if len(inputs)!=12 or len(canonical)!=72 or len(native)!=216 or len(invalid)!=216:
        raise SystemExit(f"shape mismatch: inputs={len(inputs)} canonical={len(canonical)} native={len(native)} invalid={len(invalid)}")
    initial_by_scenario: dict[int,dict[int,int]]={}
    for row in canonical:
        initial_by_scenario.setdefault(int(row["scenario_id"]),{})[int(row["bowl_id"])]=int(row["normative_snapshot_final"])
    native_by_key={}
    for row in native:
        key=(int(row["scenario_id"]),int(row["bowl_id"]),int(row["n_index"]))
        if key in native_by_key: raise SystemExit(f"duplicate safe query {key}")
        native_by_key[key]=row
    invalid_by_key={}
    for row in invalid:
        key=(int(row["scenario_id"]),int(row["bowl_id"]),int(row["n_index"]))
        if key in invalid_by_key: raise SystemExit(f"duplicate invalid query {key}")
        invalid_by_key[key]=row

    unexpected=safe_checks=stream_checks=invalid_checks=0
    high_rejections=modulo_only_red=0
    max_k=0
    max_record=None
    expected_rows=[]
    for inp in inputs:
        sid=int(inp["scenario_id"])
        initial=initial_by_scenario.get(sid)
        if initial is None or set(initial)!=set(range(1,7)):
            raise SystemExit(f"missing six-bowl canonical state for scenario {sid}")
        final=post_stir_trace(initial)[0][-1]
        order=order_from_drop(int(inp["visible_drop_46"]))
        for bid in range(1,7):
            next_id=order[(order.index(bid)+1)%6]
            first=save((final[bid]+182)**2+179*final[next_id]+1)
            direction_number=save((first+195)**2+193*first+197*final[6])
            step=1 if direction_number%2 else -1
            stream_checks+=1
            for n_index,n in enumerate(SAFE_NS,1):
                row=native_by_key.get((sid,bid,n_index))
                if row is None:
                    unexpected+=1
                    continue
                expected_rank,k=choose_rank_short(first,step,n)
                checks=[
                    int(row["seal"])==1,
                    int(row["N"])==n,
                    int(row["production_first"])==first,
                    int(row["legacy_first"])==first,
                    int(row["production_step"])==step,
                    int(row["legacy_step"])==step,
                    int(row["rank"])==expected_rank,
                ]
                if all(checks): safe_checks+=1
                else: unexpected+=sum(not x for x in checks)
                expected_rows.append({
                    "scenario_id":str(sid),"bowl_id":str(bid),"n_index":str(n_index),
                    "N":str(n),"expected_rank":str(expected_rank),"rejections":str(k)
                })
            for n_index,n in enumerate(INVALID_NS,1):
                row=invalid_by_key.get((sid,bid,n_index))
                if row and int(row["N"])==n and row["exception"]=="ERangeError":
                    invalid_checks+=1
                else:
                    unexpected+=1

            limit=(M//HIGH_N)*HIGH_N
            if first<=limit:
                k_high=0
            elif step==1:
                k_high=M-first+1
            else:
                k_high=first-limit
            high_rejections+=int(k_high>0)
            if k_high>max_k:
                max_k=k_high
                max_record=(sid,bid,first,step,k_high)
            if k_high>0:
                correct_rank=1 if step==1 else HIGH_N
            else:
                correct_rank=first
            modulo_only=((first-1)%HIGH_N)+1
            modulo_only_red+=int(correct_rank!=modulo_only)

    timeout_exit=(root/"timeout-exit.txt").read_text(encoding="utf-8").strip()
    timeout_stdout=(root/"timeout.stdout").read_text(encoding="utf-8")
    timeout_stderr=(root/"timeout.stderr").read_text(encoding="utf-8")
    expected_marker=("ENTER_LEGACY_CHOOSE_RANK_SHORT scenario=9 bowl=3 seal=1 "
                     "N=85070591730234615865843651857942052864 "
                     "first=85112201043010074985872837957274869524 step=1")
    if timeout_exit!="124" or expected_marker not in timeout_stdout or "UNEXPECTED_COMPLETION" in timeout_stdout or timeout_stderr:
        unexpected+=1
    if (safe_checks,stream_checks,invalid_checks)!=(216,72,216):
        unexpected+=1
    if (high_rejections,modulo_only_red,max_k)!=(37,37,EXPECTED_TIMEOUT_K):
        unexpected+=1
    if max_record!=(9,3,85112201043010074985872837957274869524,1,EXPECTED_TIMEOUT_K):
        unexpected+=1

    with (root/"expected.tsv").open("w",encoding="utf-8",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=["scenario_id","bowl_id","n_index","N","expected_rank","rejections"],delimiter="\t",lineterminator="\n")
        writer.writeheader(); writer.writerows(expected_rows)
    summary={
        "stage":"Stage26/DISCOVERY13_SHORT_REJECTION",
        "scenarios":12,"streams":72,"safe_queries":216,"safe_rank":safe_checks,
        "invalid_short":invalid_checks,"high_n_rejections":high_rejections,
        "high_n_total":72,"max_required_K":str(max_k),"max_K_scenario":9,"max_K_bowl":3,
        "modulo_only_expected_red":modulo_only_red,
        "legacy_timeout_exit":timeout_exit,"legacy_timeout_seconds":2,
        "unexpected":unexpected,
        "acceptance":"STAGE26_EXPECTED_RED_AND_LIVE_LEGACY_PATH_PASS"
    }
    (root/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    line=(f"scenarios=12 streams=72 safe_queries=216 safe_rank={safe_checks}/216 "
          f"invalid_short={invalid_checks}/216 high_n_rejections={high_rejections}/72 "
          f"max_K={max_k} modulo_only_red={modulo_only_red} "
          f"legacy_timeout=EXPECTED_124 unexpected={unexpected}")
    (root/"summary.txt").write_text(line+"\n",encoding="utf-8")
    print(line)
    if unexpected: raise SystemExit(f"Stage26 verification failed: unexpected={unexpected}")
    return summary

if __name__=="__main__":
    if len(sys.argv)!=3 or sys.argv[1]!="verify":
        raise SystemExit("usage: stage26_short_rejection_oracle.py verify EVIDENCE_DIR")
    verify(Path(sys.argv[2]))
