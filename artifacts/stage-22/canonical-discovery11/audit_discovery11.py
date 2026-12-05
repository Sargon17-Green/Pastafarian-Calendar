"""Independent exact integer audit; no candidate implementation or other language branch."""
import csv, json, sys
from pathlib import Path
from itertools import permutations
from decimal import Decimal

M = 2**127-1
ORDERS = tuple(permutations(range(1,7)))
def save(x): return 1 + (x-1)%M
def integer(x):
    n = Decimal(x)
    assert n == int(n)
    return int(n)
def arr(x): return [integer(v) for v in x.strip("{}").split(",")]
def rows(name):
    with (Path(sys.argv[1])/name).open(newline="",encoding="utf8") as f:
        return list(csv.DictReader(f))
def order(x): return list(ORDERS[(x-1)%720])
def drop_round(bowls,d,i,stones,ids,mutable):
    pours = [save(d*d + stones[p]*bowls[ids[p]-1] + (3+2*p)*i) for p in range(3)] + [0]*3
    result = bowls.copy()
    for p, physical in enumerate(ids):
        j=physical-1
        prev=ids[(p-1)%6]-1
        nxt=ids[(p+1)%6]-1
        old=result if mutable else bowls
        z=old[j]+2*old[prev]+3*old[nxt]+pours[p]+d+stones[p%5]
        result[j]=save(z*z+5*old[prev]*old[nxt]+i*(p+1))
    return result
def stir(bowls,i):
    s=save(sum(bowls)+149*i)
    ids=order(s)
    result=[None]*6
    for p,physical in enumerate(ids):
        j=physical-1
        prev=ids[(p-1)%6]-1
        nxt=ids[(p+1)%6]-1
        z=bowls[j]+3*bowls[prev]+5*bowls[nxt]+s+i+(p+1)**2
        result[j]=save(z*z+7*bowls[prev]*bowls[nxt])
    return ids,result
cases=("foundation_equal","before_after","after_before","modulus_gap")
inputs=rows("discovery11_input.csv")
assert len(inputs)==184 and {r["case_id"] for r in inputs}==set(cases)
data={}
for case in cases:
    records=sorted((r for r in inputs if r["case_id"]==case),key=lambda r:int(r["drop_index"]))
    assert [int(r["drop_index"]) for r in records]==list(range(1,47))
    bowls=arr(records[0]["old_bowls"])
    trace=[]
    for i,r in enumerate(records,1):
        assert bowls==arr(r["old_bowls"]), (case,i,"normative preceding state")
        d=integer(r["raw_drop"])
        stones=arr(r["stones"])
        ids=order(d)
        scar=drop_round(bowls,d,i,stones,ids,True)
        bowls=drop_round(bowls,d,i,stones,ids,False)
        trace.append(dict(step=i,source_kind="DROP",source_index=i,order_memory=ids,bowls=bowls,legacy_scar=scar))
    for i in range(1,13):
        ids,bowls=stir(bowls,i)
        trace.append(dict(step=46+i,source_kind="STIR",source_index=i,order_memory=ids,bowls=bowls,legacy_scar=None))
    data[case]=(trace,ids,bowls)
    match=sum(trace[45]["order_memory"][p]==ids[p] for p in (0,1,5))
    print(case, "DROP46", trace[45]["order_memory"], "STIR12",ids,"MATCH",match)
    if case=="foundation_equal": assert match==0 and trace[45]["order_memory"]==[4,5,2,3,6,1] and ids==[1,6,5,2,4,3]
for name in ("discovery11_expected.csv","discovery11_actual.csv"):
    result=rows(name)
    assert len(result)==4 and {r["case_id"] for r in result}==set(cases)
    for r in result:
        expected=data[r["case_id"]]
        actual=(json.loads(r["trace"],parse_float=Decimal),arr(r["queried_order"]),arr(r["final_bowls"]))
        assert actual==expected,(name,r["case_id"])
    print(name,"232/232 exact steps")
print("DISCOVERY11_INDEPENDENT_PYTHON_AUDIT=PASS")
