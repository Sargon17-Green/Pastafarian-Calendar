#!/usr/bin/env python3
"""Independent Stage19 production oracle using itertools permutations."""
from __future__ import annotations
import csv
import sys
from itertools import permutations
from pathlib import Path

PERMUTATIONS=tuple(permutations((1,2,3,4,5,6)))
QUOTIENTS=(-3,-2,-1,0,1,2,3,10**35,-(10**35))


def order_text(order):
    return "".join(str(x) for x in order)


def correct_next(order,bowl_id):
    return order[(order.index(bowl_id)+1)%6]


def seeded_next(order,bowl_id):
    return order[bowl_id%6]


def write_tsv(path,header,rows):
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,delimiter="\t",lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def read_tsv(path):
    with path.open("r",encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def generate(directory):
    directory.mkdir(parents=True,exist_ok=True)
    write_tsv(directory/"expected_ordinal.tsv",("ordinal","expected_order"),
              ((i,order_text(p)) for i,p in enumerate(PERMUTATIONS,start=1)))
    rows=[]
    drop_case=case_id=0
    for q in QUOTIENTS:
        for offset in range(1,721):
            drop_case+=1
            value=q*720+offset
            rank1=((value-1)%720)+1
            order=PERMUTATIONS[rank1-1]
            for bowl_id in range(1,7):
                case_id+=1
                correct=correct_next(order,bowl_id)
                seeded=seeded_next(order,bowl_id)
                classification="SEEDED_MATCH" if correct==seeded else "SEEDED_RED"
                rows.append((case_id,drop_case,q,offset,value,order_text(order),
                             bowl_id,correct,seeded,classification))
    write_tsv(directory/"expected.tsv",
              ("case_id","drop_case","quotient","offset","drop_value","order",
               "queried_bowl_id","production_next","seeded_next","classification"),rows)
    print({"ordinal_rows":720,"drop_values":drop_case,"query_cases":case_id})


def verify(directory):
    expected_ord=read_tsv(directory/"expected_ordinal.tsv")
    native_ord=read_tsv(directory/"native_ordinal.tsv")
    if len(expected_ord)!=720 or len(native_ord)!=720:
        raise AssertionError("ordinal row count")
    for i,(e,a) in enumerate(zip(expected_ord,native_ord,strict=True),start=1):
        expected=order_text(PERMUTATIONS[i-1])
        if e["ordinal"]!=str(i) or e["expected_order"]!=expected:
            raise AssertionError(f"ordinal oracle {i}")
        if a["ordinal"]!=str(i) or a["production_order"]!=expected:
            raise AssertionError(f"production ordinal {i}")
    expected=read_tsv(directory/"expected.tsv")
    native=read_tsv(directory/"native.tsv")
    if len(expected)!=38880 or len(native)!=38880:
        raise AssertionError("query row count")
    red=match=0
    per_bowl={b:[0,0] for b in range(1,7)}
    for e,a in zip(expected,native,strict=True):
        value=int(e["drop_value"])
        rank1=((value-1)%720)+1
        order=PERMUTATIONS[rank1-1]
        bowl_id=int(e["queried_bowl_id"])
        correct=correct_next(order,bowl_id)
        seeded=seeded_next(order,bowl_id)
        classification="SEEDED_MATCH" if correct==seeded else "SEEDED_RED"
        expected_drop_case=(int(e["case_id"])-1)//6+1
        if (e["order"]!=order_text(order) or int(e["drop_case"])!=expected_drop_case or
            int(e["quotient"])*720+int(e["offset"])!=value or
            (e["production_next"],e["seeded_next"],e["classification"])!=(str(correct),str(seeded),classification)):
            raise AssertionError(f"independent expectation at {e['case_id']}")
        for field in ("case_id","drop_case","quotient","offset","drop_value","order",
                      "queried_bowl_id","production_next","seeded_next","classification"):
            if a[field]!=e[field]:
                raise AssertionError(f"native mismatch {field} at {e['case_id']}")
        if a["production_next"]!=str(correct):
            raise AssertionError(f"production mapping at {e['case_id']}")
        if classification=="SEEDED_RED":
            red+=1; per_bowl[bowl_id][0]+=1
        else:
            match+=1; per_bowl[bowl_id][1]+=1
    if (red,match)!=(32400,6480):
        raise AssertionError((red,match))
    if any(v!=[5400,1080] for v in per_bowl.values()):
        raise AssertionError(per_bowl)
    invalid={}
    for line in (directory/"invalid-checks.txt").read_text(encoding="utf-8").splitlines():
        k,v=line.split("=",1); invalid[k]=v
    if invalid!={"production_query_0":"REJECTED","production_query_7":"REJECTED",
                 "seeded_query_0":"REJECTED","seeded_query_7":"REJECTED"}:
        raise AssertionError(invalid)
    print("720/720 ordinal outputs GREEN; 6480/6480 live drop values; 38880/38880 production next-bowl results GREEN; 32400 seeded RED; 6480 seeded MATCH; 5400 RED + 1080 MATCH per ID; 4/4 invalid boundaries rejected; 0 unexpected")


def main():
    if len(sys.argv)<2: raise SystemExit("usage: oracle.py generate DIR|verify DIR")
    if sys.argv[1]=="generate" and len(sys.argv)==3: generate(Path(sys.argv[2]))
    elif sys.argv[1]=="verify" and len(sys.argv)==3: verify(Path(sys.argv[2]))
    else: raise SystemExit("invalid command or arguments")


if __name__=="__main__": main()
