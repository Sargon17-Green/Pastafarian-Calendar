#!/usr/bin/env python3
"""Independent Python-integer oracle for production AskBowl circular integration."""
from __future__ import annotations
import csv
import json
import sys
from pathlib import Path
from stage23_order_at46_patch_oracle import order_from_drop, post_stir_trace, read_tsv, save

def verify(root: Path) -> dict[str, int | str]:
    stage20=root/"stage20-inputs"
    inputs=read_tsv(stage20/"oracle_inputs.tsv")
    canonical=read_tsv(stage20/"oracle_canonical.tsv")
    native=read_tsv(root/"native.tsv")
    if len(inputs)!=12 or len(canonical)!=72 or len(native)!=72:
        raise SystemExit(f"shape mismatch: inputs={len(inputs)} canonical={len(canonical)} native={len(native)}")
    initial_by_scenario: dict[int,dict[int,int]]={}
    for row in canonical:
        sid=int(row["scenario_id"]); bid=int(row["bowl_id"])
        initial_by_scenario.setdefault(sid,{})[bid]=int(row["normative_snapshot_final"])
    native_by_key: dict[tuple[int,int],dict[str,str]]={}
    for row in native:
        key=(int(row["scenario_id"]),int(row["bowl_id"]))
        if key in native_by_key: raise SystemExit(f"duplicate native key: {key}")
        native_by_key[key]=row

    unexpected=final_checks=latch_checks=next_checks=0
    prod_first_checks=legacy_first_checks=prod_step_checks=legacy_step_checks=0
    wrong_next_red=wrong_first_red=wrong_direction_red=wrong_stream_red=wrong_stream_match=0
    expected_rows=[]
    for inp in inputs:
        sid=int(inp["scenario_id"])
        initial=initial_by_scenario.get(sid)
        if initial is None or set(initial)!=set(range(1,7)):
            raise SystemExit(f"missing six-bowl canonical snapshot for scenario {sid}")
        trace,_=post_stir_trace(initial)
        final_bowls=trace[-1]
        order=order_from_drop(int(inp["visible_drop_46"]))
        order_text=",".join(map(str,order))
        scenario_latch_ok=True
        for bid in range(1,7):
            row=native_by_key.get((sid,bid))
            if row is None:
                unexpected+=1
                scenario_latch_ok=False
                continue
            pos=order.index(bid)
            next_id=order[(pos+1)%6]
            seal=1
            first=save((final_bowls[bid]+seal+181)**2+179*final_bowls[next_id]+seal)
            direction_number=save((first+seal+194)**2+first*193+final_bowls[6]*197)
            step=1 if direction_number%2 else -1
            if row["latched_order"]!=order_text:
                scenario_latch_ok=False
                unexpected+=1
            if int(row["seal"])!=seal:
                unexpected+=1
            if int(row["production_next"])==next_id and int(row["legacy_next"])==next_id:
                next_checks+=1
            else:
                unexpected+=1
            if int(row["queried_value"])==final_bowls[bid] and int(row["next_value"])==final_bowls[next_id]:
                final_checks+=1
            else:
                unexpected+=1
            if int(row["production_first"])==first:
                prod_first_checks+=1
            else:
                unexpected+=1
            if int(row["legacy_first"])==first:
                legacy_first_checks+=1
            else:
                unexpected+=1
            if int(row["production_step"])==step:
                prod_step_checks+=1
            else:
                unexpected+=1
            if int(row["legacy_step"])==step:
                legacy_step_checks+=1
            else:
                unexpected+=1

            wrong_next=order[min(pos+1,5)]
            wrong_first=save((final_bowls[bid]+seal+181)**2+179*final_bowls[wrong_next]+seal)
            wrong_direction_number=save((wrong_first+seal+194)**2+wrong_first*193+final_bowls[6]*197)
            wrong_step=1 if wrong_direction_number%2 else -1
            wrong_next_red+=int(wrong_next!=next_id)
            wrong_first_red+=int(wrong_first!=first)
            wrong_direction_red+=int(wrong_step!=step)
            if (wrong_next,wrong_first,wrong_step)!=(next_id,first,step): wrong_stream_red+=1
            else: wrong_stream_match+=1
            expected_rows.append({
                "scenario_id":str(sid),"bowl_id":str(bid),"order":order_text,
                "expected_next":str(next_id),"wrong_linear_next":str(wrong_next),
                "expected_first":str(first),"wrong_linear_first":str(wrong_first),
                "expected_direction_step":str(step),"wrong_linear_direction_step":str(wrong_step)
            })

        if scenario_latch_ok:
            latch_checks+=1

    invalid=(root/"invalid-checks.txt").read_text(encoding="utf-8").splitlines()
    if invalid!=["INVALID_PRODUCTION=2/2","INVALID_LEGACY=2/2"]: unexpected+=1
    if len(native_by_key)!=72: unexpected+=1
    if (final_checks,latch_checks,next_checks,prod_first_checks,legacy_first_checks,prod_step_checks,legacy_step_checks)!=(72,12,72,72,72,72,72): unexpected+=1
    if (wrong_next_red,wrong_first_red,wrong_direction_red,wrong_stream_red,wrong_stream_match)!=(12,12,9,12,60): unexpected+=1

    with (root/"expected.tsv").open("w",encoding="utf-8",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=[
            "scenario_id","bowl_id","order","expected_next","wrong_linear_next",
            "expected_first","wrong_linear_first","expected_direction_step","wrong_linear_direction_step"
        ],delimiter="\t",lineterminator="\n")
        writer.writeheader(); writer.writerows(expected_rows)
    summary={
        "stage":"Stage25/PATCH12_NEXT_BOWL_CIRCULAR",
        "scenarios":12,"queries":72,
        "production_ask_bowl":prod_first_checks,
        "production_next_bowl":next_checks,
        "live_legacy_ask_bowl":legacy_first_checks,
        "final_bowl_values":final_checks,"drop46_latch":latch_checks,
        "linear_clamp_next_red":wrong_next_red,"linear_clamp_first_red":wrong_first_red,
        "linear_clamp_direction_red":wrong_direction_red,
        "linear_clamp_full_stream_red":wrong_stream_red,
        "linear_clamp_full_stream_match":wrong_stream_match,
        "invalid_production":"2/2","invalid_legacy":"2/2",
        "unexpected":unexpected,
        "acceptance":"STAGE25_LEGACY_RETAINED_AND_FULL_REGRESSION_GREEN"
    }
    (root/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    line=(f"scenarios=12 queries=72 production_ask_bowl={prod_first_checks}/72 "
          f"production_next={next_checks}/72 legacy_ask_bowl={legacy_first_checks}/72 "
          f"final_bowls={final_checks}/72 latch={latch_checks}/12 "
          f"linear_clamp_red={wrong_stream_red} match={wrong_stream_match} "
          f"direction_red={wrong_direction_red} unexpected={unexpected}")
    (root/"summary.txt").write_text(line+"\n",encoding="utf-8")
    print(line)
    if unexpected: raise SystemExit(f"Stage25 verification failed: unexpected={unexpected}")
    return summary

if __name__=="__main__":
    if len(sys.argv)!=3 or sys.argv[1]!="verify":
        raise SystemExit("usage: stage25_ask_bowl_circular_oracle.py verify EVIDENCE_DIR")
    verify(Path(sys.argv[2]))
