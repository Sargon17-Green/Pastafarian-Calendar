"""Independent Python audit for DISCOVERY12 fixed-name successor divergence."""
import csv
import sys
from collections import Counter
from pathlib import Path

def rows(name):
    with (Path(sys.argv[1]) / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def arr(value):
    value=value.strip()
    if not value or value=="{}":
        return []
    return [int(x) for x in value.strip("{}").split(",")]

expected={(r["case_id"],int(r["queried_id"])):r for r in rows("discovery12_expected.csv")}
actual={(r["case_id"],int(r["queried_id"])):r for r in rows("discovery12_actual.csv")}
cases={"foundation_equal","before_after","after_before","modulus_gap"}
assert len(expected)==len(actual)==24
assert set(expected)==set(actual)
per_case=Counter()
matches=mismatches=0
for key,e in expected.items():
    a=actual[key]
    latch=arr(e["order_at_46_latch"])
    q=key[1]
    assert len(latch)==6 and sorted(latch)==[1,2,3,4,5,6]
    correct=latch[(latch.index(q)+1)%len(latch)]
    legacy=1 if q==6 else q+1
    assert int(e["expected_next_id"])==correct
    assert int(e["legacy_next_id"])==legacy
    assert int(a["legacy_next_id"])==legacy
    assert arr(a["order_context"])==latch
    if legacy==correct:
        matches+=1
        per_case[key[0]]+=1
    else:
        mismatches+=1

assert matches==5 and mismatches==19
assert {c:per_case[c] for c in cases}=={
 "foundation_equal":3,"before_after":1,"after_before":1,"modulus_gap":0}
print("DISCOVERY12_CASES=4/4")
print("DISCOVERY12_QUERIES=24/24")
print("DISCOVERY12_LEGACY_MATCHES=5/24")
print("DISCOVERY12_EXPECTED_RED_MISMATCHES=19/24")
print("DISCOVERY12_PER_CASE_COUNTS=3,1,1,0")
print("DISCOVERY12_INDEPENDENT_PYTHON_AUDIT=PASS")
