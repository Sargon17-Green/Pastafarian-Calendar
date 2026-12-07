#!/usr/bin/env python3
"""Independent model and source-contract audit for Stage39/PATCH19."""
from __future__ import annotations

import pathlib
import re
import sys

actual_path, source_path, probe_path = map(pathlib.Path, sys.argv[1:4])
actual = actual_path.read_text(encoding="utf-8").splitlines()
source = source_path.read_text(encoding="utf-8")
probe = probe_path.read_text(encoding="utf-8")

case_rows = {}
thread_row = None
summary_row = None
for line in actual:
    fields = line.split("\t")
    if fields[0] == "CASE":
        if len(fields) != 3 or fields[1] in case_rows:
            raise SystemExit("invalid or duplicate CASE row: " + line)
        case_rows[fields[1]] = fields[2]
    elif fields[0] == "THREADS":
        if thread_row is not None:
            raise SystemExit("duplicate THREADS row")
        thread_row = fields
    elif fields[0] == "SUMMARY":
        if summary_row is not None:
            raise SystemExit("duplicate SUMMARY row")
        summary_row = fields
    else:
        raise SystemExit("unknown output row: " + line)

# Independent model: a deliberately poor year-number key plus three exact guards.
cache: dict[int, tuple[int, int, int, str]] = {}

def put(year: int, c_day: int, open_gate: int, close_gate: int, value: str) -> None:
    cache[year] = (c_day, open_gate, close_gate, value)

def get(year: int, c_day: int, open_gate: int, close_gate: int) -> str | None:
    entry = cache.get(year)
    if entry is None:
        return None
    if entry[:3] != (c_day, open_gate, close_gate):
        return None
    return entry[3]

expected: dict[str, str] = {}
year, next_year = 5000, 5001
c1, c2 = -15055671, -15055670
open1, close1 = -15057703, -15053459
open2, close2 = open1 + 1, close1 + 1
expected["year5000_anchor"] = "5000,-15057703,-15053459"
expected["next_year_number"] = "5001"

put(year, c1, open1, close1, "v1")
expected["initial_count"] = str(len(cache))
expected["exact_hit"] = "HIT" if get(year, c1, open1, close1) else "MISS"
expected["calculation_day_guard_miss"] = "MISS" if get(year, c2, open1, close1) is None else "HIT"
expected["open_gate_guard_miss"] = "MISS" if get(year, c1, open2, close1) is None else "HIT"
expected["close_gate_guard_miss"] = "MISS" if get(year, c1, open1, close2) is None else "HIT"
expected["mismatch_non_evicting"] = "HIT" if get(year, c1, open1, close1) else "MISS"

put(year, c2, open1, close1, "v2")
expected["same_key_replace_count"] = str(len(cache))
expected["old_fingerprint_miss"] = "MISS" if get(year, c1, open1, close1) is None else "HIT"
expected["new_fingerprint_hit"] = "HIT" if get(year, c2, open1, close1) else "MISS"

put(next_year, c1, open1, close1, "v3")
expected["distinct_year_key_count"] = str(len(cache))
expected["distinct_year_hit"] = "HIT" if get(next_year, c1, open1, close1) else "MISS"
expected["old_year_hit"] = "HIT" if get(year, c2, open1, close1) else "MISS"

put(year, c2, open1, close1, "v4")
expected["same_guard_replace_value"] = "HIT" if get(year, c2, open1, close1) == "v4" else "MISS"
cache.clear()
expected["clear_count"] = str(len(cache))

if case_rows != expected:
    missing = sorted(set(expected) - set(case_rows))
    extra = sorted(set(case_rows) - set(expected))
    wrong = {k: (expected.get(k), case_rows.get(k))
             for k in expected.keys() & case_rows.keys()
             if expected[k] != case_rows[k]}
    raise SystemExit(f"case/model mismatch missing={missing} extra={extra} wrong={wrong}")

if thread_row is None or len(thread_row) != 6:
    raise SystemExit("missing or malformed THREADS row")
threads, iterations, wrong_hits, misses, final_count = map(int, thread_row[1:])
if threads != 8 or iterations != 1000 or wrong_hits != 0:
    raise SystemExit("thread stress contract failed")
if not 0 <= misses <= threads * iterations or final_count != 1:
    raise SystemExit("thread miss/count bounds failed")

if summary_row is None or len(summary_row) != 6:
    raise SystemExit("missing or malformed SUMMARY row")
summary_cases, summary_threads, summary_iterations, summary_wrong, summary_count = map(int, summary_row[1:])
if (summary_cases, summary_threads, summary_iterations, summary_wrong, summary_count) != (
    len(expected), threads, iterations, wrong_hits, final_count
):
    raise SystemExit("summary row does not match independently checked rows")

# Static source-contract audit.
required_source = [
    "FEntries.Sorted := True",
    "FEntries.IndexOf(Key)",
    "BigToInt64Exact(Year.Ano.Numero)",
    "BigCompare(Entry.CalculationDayFingerprint,",
    "BigCompare(Entry.OpenGate, Year.Ano.Par.Abertura)",
    "BigCompare(Entry.CloseGate, Year.Ano.Par.Fecho)",
    "FLock.Acquire",
    "FLock.Release",
    "Value: IYearStructureCacheValue",
    "function CacheGetWithActionGuard",
    "procedure CachePutWithGuard",
    "TYearStructureCache = class",
]
for token in required_source:
    if token not in source:
        raise SystemExit("source contract missing: " + token)
if "FEntries.Delete" in source:
    raise SystemExit("guard mismatch must not evict the old year-number entry")
key_block = re.search(
    r"function TYearStructureCache\.KeyOf.*?begin(.*?)end;",
    source, re.S
)
if not key_block:
    raise SystemExit("could not isolate key function")
if "Year.Ano.Numero" not in key_block.group(1) or "BigToInt64Exact" not in key_block.group(1):
    raise SystemExit("map key is not exactly year.number")
if any(token in key_block.group(1) for token in (
    "CalculationDayFingerprint", "Abertura", "Fecho", "OpenGate", "CloseGate"
)):
    raise SystemExit("guard material leaked into the map key")
if "TCriticalSection" not in source or source.count("FLock.Acquire") < 4:
    raise SystemExit("cache operations are not all protected by a critical section")
if "Year5000(CalculationDay)" not in probe or "Selector.NextYear" not in probe:
    raise SystemExit("probe is not using the production year-selection seam")

print(
    "STAGE39_PATCH19_PASS "
    f"cases={len(expected)} threads={threads} iterations={iterations} "
    f"wrong_hits={wrong_hits} cache_key=year_number_only guards=3"
)
