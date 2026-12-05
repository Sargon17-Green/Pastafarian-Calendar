#!/usr/bin/env python3
"""Independent Python-integer oracle for Stage29 production wide selection."""
from __future__ import annotations
import csv
import json
import sys
from pathlib import Path
from stage23_order_at46_patch_oracle import order_from_drop, post_stir_trace, read_tsv, save

M = 2**127 - 1
M2 = M * M
M3 = M2 * M
SAFE_NS = (M + 1, M2, M2 + 1, M3)
HIGH_N = M2 // 2 + 1
ALL_NS = SAFE_NS + (HIGH_N,)
INVALID_NS = (0, -1, M)
EXPECTED_MAX_K = 14466931696945930991609869266072424949561160579677309156139393381469893165058
EXPECTED_MAX_FIRST = 85112201043010074985872837957274869524
INVALID_STREAMS = ((0, 1), (M + 1, 1), (1, 0), (1, 2))
EDGE_STREAMS = ((1, 1), (1, -1), (M, 1), (M, -1))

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
        digit = (first - 1 + j * step) % M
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
    invalid_stream = read_tsv(root / "invalid_stream.tsv")
    edge = read_tsv(root / "edge.tsv")
    if (len(inputs), len(canonical), len(native), len(invalid), len(invalid_stream), len(edge)) != (12, 72, 360, 216, 4, 4):
        raise SystemExit(f"shape mismatch: inputs={len(inputs)} canonical={len(canonical)} native={len(native)} invalid={len(invalid)} invalid_stream={len(invalid_stream)} edge={len(edge)}")
    initial_by_scenario: dict[int, dict[int, int]] = {}
    for row in canonical:
        initial_by_scenario.setdefault(int(row["scenario_id"]), {})[int(row["bowl_id"])] = int(row["normative_snapshot_final"])
    native_by_key = {}
    for row in native:
        key = (int(row["scenario_id"]), int(row["bowl_id"]), int(row["n_index"]))
        if key in native_by_key:
            raise SystemExit(f"duplicate native key {key}")
        native_by_key[key] = row
    invalid_by_key = {(int(r["scenario_id"]), int(r["bowl_id"]), int(r["n_index"])): r for r in invalid}
    streams = production_matches = legacy_safe = high_only = invalid_n = 0
    safe_rejections = high_rejections = unexpected = 0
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
            for n_index, n in enumerate(ALL_NS, 1):
                row = native_by_key.get((sid, bid, n_index))
                if row is None:
                    unexpected += 1
                    continue
                rank, k, wide, limit, space, places = choose_wide(first, step, n)
                checks = [
                    int(row["N"]) == n,
                    int(row["production_first"]) == first,
                    int(row["production_step"]) == step,
                    int(row["production_rank"]) == rank,
                ]
                if all(checks):
                    production_matches += 1
                else:
                    unexpected += sum(not x for x in checks)
                if n_index <= 4:
                    if row["legacy_status"] != "RAN" or int(row["legacy_rank"]) != rank or k != 0:
                        unexpected += 1
                    else:
                        legacy_safe += 1
                    safe_rejections += int(k > 0)
                else:
                    if row["legacy_status"] != "NOT_RUN_EXPECTED_RED" or row["legacy_rank"] != "NOT_RUN":
                        unexpected += 1
                    else:
                        high_only += 1
                    if k > 0:
                        high_rejections += 1
                    if k > max_k:
                        max_k = k
                        max_record = (sid, bid, first, step, k)
                expected_rows.append({
                    "scenario_id": str(sid), "bowl_id": str(bid), "n_index": str(n_index),
                    "N": str(n), "expected_rank": str(rank), "wide": str(wide),
                    "limit": str(limit), "space": str(space), "places": str(places),
                    "legacy_rejections": str(k),
                })
                if n_index == 5:
                    high_rows.append({
                        "scenario_id": str(sid), "bowl_id": str(bid), "N": str(n),
                        "first": str(first), "direction_step": str(step), "wide": str(wide),
                        "space": str(space), "limit": str(limit), "expected_rank": str(rank),
                        "legacy_rejections": str(k),
                    })
            for n_index, n in enumerate(INVALID_NS, 1):
                row = invalid_by_key.get((sid, bid, n_index))
                if row is None or int(row["N"]) != n or row["production_exception"] != "ERangeError" or row["legacy_exception"] != "ERangeError":
                    unexpected += 1
                else:
                    invalid_n += 1

    invalid_stream_map = {(int(r["case_id"])): r for r in invalid_stream}
    for case_id, (first, step) in enumerate(INVALID_STREAMS, 1):
        row = invalid_stream_map.get(case_id)
        if row is None or int(row["first"]) != first or int(row["direction_step"]) != step or row["production_exception"] != "ERangeError":
            unexpected += 1
    edge_map = {int(r["case_id"]): r for r in edge}
    for case_id, (first, step) in enumerate(EDGE_STREAMS, 1):
        row = edge_map.get(case_id)
        rank, k, wide, limit, space, places = choose_wide(first, step, SAFE_NS[0])
        if row is None or int(row["first"]) != first or int(row["direction_step"]) != step or int(row["N"]) != SAFE_NS[0] or int(row["production_rank"]) != rank or int(row["legacy_rank"]) != rank or k != 0:
            unexpected += 1

    if (streams, production_matches, legacy_safe, high_only, invalid_n, safe_rejections, high_rejections) != (72, 360, 288, 72, 216, 0, 37):
        unexpected += 1
    if max_k != EXPECTED_MAX_K or max_record != (9, 3, EXPECTED_MAX_FIRST, 1, EXPECTED_MAX_K):
        unexpected += 1
    if len(expected_rows) != 360 or len(high_rows) != 72:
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
        "stage": "Stage29/PATCH14_WIDE_SELECTION",
        "scenarios": 12, "streams": streams, "wide_queries": 360,
        "production_matches": production_matches, "legacy_safe": legacy_safe,
        "high_only": high_only, "invalid_n": invalid_n,
        "invalid_stream": len(invalid_stream), "edge": len(edge),
        "safe_rejections": safe_rejections, "high_n_rejections": high_rejections,
        "max_legacy_K": str(max_k), "max_case": "scenario9_bowl3_direction_plus1",
        "unexpected": unexpected, "acceptance": "LEGACY_RETAINED_AND_FULL_REGRESSION_GREEN",
    }
    (root / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    line = (f"streams=72 wide_queries=360 production={production_matches}/360 legacy_safe={legacy_safe}/288 "
            f"high_oracle_only={high_only}/72 invalid_n={invalid_n}/216 invalid_stream=4/4 edge=4/4 "
            f"safe_rejections={safe_rejections} high_rejections={high_rejections}/72 max_legacy_K={max_k} "
            f"max_case=scenario9_bowl3_direction_plus1 unexpected={unexpected}")
    (root / "summary.txt").write_text(line + "\n", encoding="utf-8")
    print(line)
    if unexpected:
        raise SystemExit(f"Stage29 verification failed: unexpected={unexpected}")
    return summary

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "verify":
        raise SystemExit("usage: stage29_wide_selection_oracle.py verify EVIDENCE_DIR")
    verify(Path(sys.argv[2]))
