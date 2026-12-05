#!/usr/bin/env python3
"""Independent Python-integer oracle for Stage28 wide-selection discovery."""
from __future__ import annotations
import csv
import json
import sys
from pathlib import Path
from stage23_order_at46_patch_oracle import order_from_drop, post_stir_trace, read_tsv, save

M = 2**127 - 1
SPACE = M * M
SAFE_NS = (M + 1, SPACE)
HIGH_N = SPACE // 2 + 1
INVALID_NS = (0, -1, M)
EXPECTED_MAX_K = 14466931696945930991609869266072424949561160579677309156139393381469893165058
EXPECTED_MAX_FIRST = 85112201043010074985872837957274869524

def answer_at(first: int, step: int, k: int) -> int:
    return ((first - 1 + k * step) % M) + 1

def choose_wide(first: int, step: int, n: int) -> tuple[int, int, int, int, int, int]:
    if n <= M:
        raise ValueError("ERangeError")
    places = 1
    space = M
    while space < n:
        places += 1
        space *= M
    wide = 1
    weight = 1
    for j in range(places):
        digit = answer_at(first, step, j) - 1
        wide += digit * weight
        weight *= M
    limit = (space // n) * n
    if wide <= limit:
        return ((wide - 1) % n) + 1, 0, wide, limit, space, places
    if step == 1:
        return 1, space - wide + 1, wide, limit, space, places
    return n, wide - limit, wide, limit, space, places

def verify(root: Path) -> dict[str, int | str]:
    source = root / "stage20-inputs"
    inputs = read_tsv(source / "oracle_inputs.tsv")
    canonical = read_tsv(source / "oracle_canonical.tsv")
    native = read_tsv(root / "native.tsv")
    invalid = read_tsv(root / "invalid.tsv")
    if len(inputs) != 12 or len(canonical) != 72 or len(native) != 144 or len(invalid) != 216:
        raise SystemExit(f"shape mismatch: inputs={len(inputs)} canonical={len(canonical)} native={len(native)} invalid={len(invalid)}")
    initial_by_scenario: dict[int, dict[int, int]] = {}
    for row in canonical:
        initial_by_scenario.setdefault(int(row["scenario_id"]), {})[int(row["bowl_id"])] = int(row["normative_snapshot_final"])
    native_by_key = {}
    for row in native:
        key = (int(row["scenario_id"]), int(row["bowl_id"]), int(row["n_index"]))
        if key in native_by_key:
            raise SystemExit(f"duplicate native key {key}")
        native_by_key[key] = row
    invalid_by_key = {}
    for row in invalid:
        key = (int(row["scenario_id"]), int(row["bowl_id"]), int(row["n_index"]))
        if key in invalid_by_key:
            raise SystemExit(f"duplicate invalid key {key}")
        invalid_by_key[key] = row

    streams = safe_results = invalid_wide = high_rejections = safe_rejections = unexpected = 0
    max_k = 0
    max_record = None
    expected_rows = []
    high_rows = []
    for inp in inputs:
        sid = int(inp["scenario_id"])
        initial = initial_by_scenario.get(sid)
        if initial is None or set(initial) != set(range(1, 7)):
            raise SystemExit(f"missing canonical bowls for scenario {sid}")
        final = post_stir_trace(initial)[0][-1]
        order = order_from_drop(int(inp["visible_drop_46"]))
        for bid in range(1, 7):
            next_id = order[(order.index(bid) + 1) % 6]
            first = save((final[bid] + 182) ** 2 + 179 * final[next_id] + 1)
            direction_number = save((first + 195) ** 2 + 193 * first + 197 * final[6])
            step = 1 if direction_number % 2 else -1
            streams += 1
            for n_index, n in enumerate(SAFE_NS, 1):
                row = native_by_key.get((sid, bid, n_index))
                if row is None:
                    unexpected += 1
                    continue
                expected, k, wide, limit, space, places = choose_wide(first, step, n)
                checks = [
                    int(row["N"]) == n,
                    int(row["production_first"]) == first,
                    int(row["legacy_first"]) == first,
                    int(row["production_step"]) == step,
                    int(row["legacy_step"]) == step,
                    int(row["legacy_rank"]) == expected,
                    k == 0,
                ]
                if all(checks):
                    safe_results += 1
                else:
                    unexpected += sum(not check for check in checks)
                safe_rejections += int(k > 0)
                expected_rows.append({
                    "scenario_id": str(sid), "bowl_id": str(bid), "n_index": str(n_index),
                    "N": str(n), "expected_rank": str(expected), "wide": str(wide),
                    "limit": str(limit), "space": str(space), "places": str(places),
                    "legacy_rejections": str(k),
                })
            rank, k, wide, limit, space, places = choose_wide(first, step, HIGH_N)
            high_rows.append({
                "scenario_id": str(sid), "bowl_id": str(bid), "N": str(HIGH_N),
                "first": str(first), "direction_step": str(step), "wide": str(wide),
                "space": str(space), "limit": str(limit), "expected_rank": str(rank),
                "legacy_rejections": str(k),
            })
            if k > 0:
                high_rejections += 1
            if k > max_k:
                max_k = k
                max_record = (sid, bid, first, step, k)
            for n_index, n in enumerate(INVALID_NS, 1):
                row = invalid_by_key.get((sid, bid, n_index))
                if row is None or int(row["N"]) != n or row["legacy_exception"] != "ERangeError":
                    unexpected += 1
                else:
                    invalid_wide += 1

    if (streams, safe_results, invalid_wide, high_rejections, safe_rejections) != (72, 144, 216, 37, 0):
        unexpected += 1
    if max_k != EXPECTED_MAX_K or max_record != (9, 3, EXPECTED_MAX_FIRST, 1, EXPECTED_MAX_K):
        unexpected += 1
    if len(expected_rows) != 144 or len(high_rows) != 72:
        unexpected += 1

    fields = ["scenario_id", "bowl_id", "n_index", "N", "expected_rank", "wide", "limit", "space", "places", "legacy_rejections"]
    with (root / "expected.tsv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(expected_rows)
    high_fields = ["scenario_id", "bowl_id", "N", "first", "direction_step", "wide", "space", "limit", "expected_rank", "legacy_rejections"]
    with (root / "high_expected.tsv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=high_fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(high_rows)
    summary = {
        "stage": "Stage28/DISCOVERY14_WIDE_SELECTION",
        "scenarios": 12, "streams": streams, "safe_queries": 144,
        "safe_results": safe_results, "safe_rejections": safe_rejections,
        "invalid_wide": invalid_wide, "high_n_queries": 72,
        "high_n_rejections": high_rejections, "max_legacy_K": str(max_k),
        "max_case": "scenario9_bowl3_direction_plus1",
        "unexpected": unexpected,
        "acceptance": "STAGE28_EXPECTED_RED_AND_LIVE_LEGACY_PATH_PASS",
    }
    (root / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    line = (f"streams=72 safe_queries=144 safe_results={safe_results}/144 invalid_wide={invalid_wide}/216 "
            f"safe_rejections={safe_rejections} high_n_rejections={high_rejections}/72 "
            f"max_legacy_K={max_k} max_case=scenario9_bowl3_direction_plus1 unexpected={unexpected}")
    (root / "summary.txt").write_text(line + "\n", encoding="utf-8")
    print(line)
    if unexpected:
        raise SystemExit(f"Stage28 verification failed: unexpected={unexpected}")
    return summary

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "verify":
        raise SystemExit("usage: stage28_wide_selection_oracle.py verify EVIDENCE_DIR")
    verify(Path(sys.argv[2]))
