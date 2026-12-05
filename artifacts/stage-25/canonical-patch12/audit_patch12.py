"""Independent Python audit for PATCH12 circular successor selection."""
import csv
import sys
from pathlib import Path

def rows(name):
    with (Path(sys.argv[1]) / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def arr(value):
    value=value.strip()
    if not value or value=="{}":
        return []
    return [int(x) for x in value.strip("{}").split(",")]

expected={(r["case_id"],int(r["queried_id"])):r for r in rows("patch12_expected.csv")}
actual={(r["case_id"],int(r["queried_id"])):r for r in rows("patch12_actual.csv")}
assert len(expected)==len(actual)==24
assert set(expected)==set(actual)
selected_matches=legacy_matches=legacy_mismatches=0
for key,e in expected.items():
    a=actual[key]
    latch=arr(e["order_at_46_latch"])
    q=key[1]
    assert len(latch)==6 and sorted(latch)==[1,2,3,4,5,6]
    correct=latch[(latch.index(q)+1)%len(latch)]
    legacy=1 if q==6 else q+1
    assert int(e["expected_next_id"])==correct
    assert int(e["legacy_next_id"])==legacy
    selected_value=int(a["selected_next_id"])
    legacy_value=int(a["legacy_next_id"])
    assert selected_value==correct, key
    assert legacy_value==legacy, key
    assert arr(a["order_context"])==latch, key
    selected_matches+=int(selected_value==correct)
    legacy_matches+=int(legacy_value==correct)
    legacy_mismatches+=int(legacy_value!=correct)

assert selected_matches==24
assert legacy_matches==5 and legacy_mismatches==19
print("PATCH12_CASES=4/4")
print("PATCH12_QUERIES=24/24")
print("PATCH12_SELECTED_SUCCESSOR_MATCHES=24/24")
print("PATCH12_LEGACY_MATCHES=5/24")
print("PATCH12_LEGACY_MISMATCHES=19/24")
print("PATCH12_INDEPENDENT_PYTHON_AUDIT=PASS")
