"""கட்டம் 22 இன் நியமத் தடத்துடன் PATCH11 வரிசைப் பூட்டை ஒப்பிடும் தனித்த Python தணிக்கை."""
import csv
import json
import sys
from pathlib import Path

def read_rows(name):
    with (Path(sys.argv[1]) / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def arr(value):
    value = value.strip()
    if not value or value == "{}":
        return []
    return [int(part) for part in value.strip("{}").split(",")]

expected_rows = {row["case_id"]: row for row in read_rows("patch11_expected.csv")}
actual_rows = {row["case_id"]: row for row in read_rows("patch11_actual.csv")}
cases = {"foundation_equal", "before_after", "after_before", "modulus_gap"}
assert set(expected_rows) == cases, (set(expected_rows), cases)
assert set(actual_rows) == cases, (set(actual_rows), cases)

for case in sorted(cases):
    expected = expected_rows[case]
    actual = actual_rows[case]
    expected_trace = json.loads(expected["trace"])
    actual_trace = json.loads(actual["trace"])
    expected_latch = arr(expected["order_at_46_latch"])
    actual_latch = arr(actual["order_at_46_latch"])
    assert len(expected_trace) == len(actual_trace) == 58
    assert actual_trace == expected_trace, case
    assert actual_latch == expected_latch, case
    assert actual_latch == [int(v) for v in expected_trace[45]["order_memory"]], case
    assert all(step["order_at_46_latch"] is None for step in actual_trace[:45]), case
    assert all(step["order_at_46_latch"] == actual_latch for step in actual_trace[45:]), case
    assert arr(actual["queried_order"]) == arr(expected["queried_order"]), case
    assert arr(actual["queried_order"]) == [int(v) for v in actual_trace[57]["order_memory"]], case
    assert arr(actual["final_bowls"]) == arr(expected["final_bowls"]), case
    assert [step["step"] for step in actual_trace] == list(range(1, 59)), case

anchor = actual_rows["foundation_equal"]
assert arr(anchor["order_at_46_latch"]) == [4, 5, 2, 3, 6, 1]
assert arr(anchor["queried_order"]) == [1, 6, 5, 2, 4, 3]
print("PATCH11_CASES=4/4")
print("PATCH11_TRACE_STEPS=232/232")
print("PATCH11_PRE_LATCH_NULL=180/180")
print("PATCH11_POST_LATCH_CONSTANT=52/52")
print("PATCH11_GENERAL_MEMORY_FINAL=STIR12")
print("PATCH11_INDEPENDENT_PYTHON_AUDIT=PASS")
