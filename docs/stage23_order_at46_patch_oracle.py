#!/usr/bin/env python3
"""Independent Python-integer trace oracle for Stage23 PostStir12 integration."""
from __future__ import annotations
import csv
import itertools
import json
import sys
from pathlib import Path

MODULUS = 2**127 - 1
PERMUTATIONS = list(itertools.permutations(range(1, 7)))

def save(value: int) -> int:
    return ((value - 1) % MODULUS) + 1

def order_from_drop(drop: int) -> tuple[int, ...]:
    return PERMUTATIONS[(drop - 1) % 720]

def next_bowl(order: tuple[int, ...], bowl_id: int) -> int:
    position = order.index(bowl_id)
    return order[(position + 1) % 6]

def post_stir_trace(initial: dict[int, int]) -> tuple[list[dict[int, int]], list[tuple[int, ...]]]:
    bowls = dict(initial)
    values: list[dict[int, int]] = []
    orders: list[tuple[int, ...]] = []
    for stir in range(1, 13):
        old = dict(bowls)
        saved_sum = save(sum(old.values()) + 149 * stir)
        order = PERMUTATIONS[(saved_sum - 1) % 720]
        updated: dict[int, int] = {}
        for position, bowl_id in enumerate(order, start=1):
            previous_id = order[(position - 2) % 6]
            next_id = order[position % 6]
            combined = old[bowl_id] + 3 * old[previous_id] + 5 * old[next_id] + saved_sum + stir + position * position
            updated[bowl_id] = save(combined * combined + 7 * old[previous_id] * old[next_id])
        bowls = updated
        values.append(dict(bowls))
        orders.append(order)
    return values, orders

def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))

def write_tsv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

def verify(root: Path) -> dict[str, int | str]:
    source = root / "stage20-inputs"
    inputs = read_tsv(source / "oracle_inputs.tsv")
    canonical = read_tsv(source / "oracle_canonical.tsv")
    native_stirs = read_tsv(root / "native_stirs.tsv")
    native_queries = read_tsv(root / "native_queries.tsv")
    if len(inputs) != 12 or len(canonical) != 72 or len(native_stirs) != 864 or len(native_queries) != 72:
        raise SystemExit(f"shape mismatch: inputs={len(inputs)} canonical={len(canonical)} stirs={len(native_stirs)} queries={len(native_queries)}")

    initial_by_scenario: dict[int, dict[int, int]] = {}
    for row in canonical:
        scenario = int(row["scenario_id"])
        bowl = int(row["bowl_id"])
        initial_by_scenario.setdefault(scenario, {})[bowl] = int(row["normative_snapshot_final"])

    stir_by_key: dict[tuple[int, int, int], dict[str, str]] = {}
    for row in native_stirs:
        key = (int(row["scenario_id"]), int(row["stir"]), int(row["bowl_id"]))
        if key in stir_by_key:
            raise SystemExit(f"duplicate native stir key: {key}")
        stir_by_key[key] = row
    query_by_key: dict[tuple[int, int], dict[str, str]] = {}
    for row in native_queries:
        key = (int(row["scenario_id"]), int(row["bowl_id"]))
        if key in query_by_key:
            raise SystemExit(f"duplicate native query key: {key}")
        query_by_key[key] = row

    unexpected = stir_checks = final_checks = next_checks = latch_scenarios = 0
    different_last_orders = wrong_last_stir_red = wrong_last_stir_match = 0
    expected_stirs: list[dict[str, str]] = []
    expected_queries: list[dict[str, str]] = []

    for inp in inputs:
        scenario = int(inp["scenario_id"])
        initial = initial_by_scenario.get(scenario)
        if initial is None or set(initial) != set(range(1, 7)):
            raise SystemExit(f"missing six pre-stir canonical bowls for scenario {scenario}")
        trace, stir_orders = post_stir_trace(initial)
        latched = order_from_drop(int(inp["visible_drop_46"]))
        last_order = stir_orders[-1]
        latched_text = ",".join(map(str, latched))
        last_text = ",".join(map(str, last_order))
        different_last_orders += int(last_order != latched)
        scenario_latch_ok = True

        for stir in range(1, 13):
            for bowl in range(1, 7):
                row = stir_by_key.get((scenario, stir, bowl))
                if row is None:
                    unexpected += 1
                    continue
                expected_value = trace[stir - 1][bowl]
                if int(row["production_value"]) == expected_value:
                    stir_checks += 1
                else:
                    unexpected += 1
                expected_stirs.append({"scenario_id":str(scenario),"stir":str(stir),"bowl_id":str(bowl),"expected_value":str(expected_value)})

        for bowl in range(1, 7):
            row = query_by_key.get((scenario, bowl))
            if row is None:
                unexpected += 1
                scenario_latch_ok = False
                continue
            expected_next = next_bowl(latched, bowl)
            recomputed_next = next_bowl(last_order, bowl)
            expected_final = trace[-1][bowl]
            checks = [
                row["latched_order"] == latched_text,
                int(row["production_next"]) == expected_next,
                int(row["legacy_next"]) == expected_next,
                int(row["production_final"]) == expected_final,
                int(row["legacy_final"]) == expected_final,
            ]
            if all(checks):
                next_checks += 1
                final_checks += 1
            else:
                unexpected += sum(not check for check in checks)
                scenario_latch_ok = False
            if row["latched_order"] != latched_text:
                scenario_latch_ok = False
            if recomputed_next != expected_next:
                wrong_last_stir_red += 1
            else:
                wrong_last_stir_match += 1
            expected_queries.append({
                "scenario_id":str(scenario),"bowl_id":str(bowl),"latched_order":latched_text,
                "last_stir_order":last_text,"expected_next":str(expected_next),
                "wrong_last_stir_next":str(recomputed_next),"expected_final":str(expected_final)
            })

        if scenario_latch_ok:
            latch_scenarios += 1

    if len(stir_by_key) != 864 or len(query_by_key) != 72:
        unexpected += 1
    if different_last_orders != 12:
        unexpected += 1
    if (stir_checks, final_checks, next_checks, latch_scenarios) != (864, 72, 72, 12):
        unexpected += 1
    if (wrong_last_stir_red, wrong_last_stir_match) != (61, 11):
        unexpected += 1
    invalid = (root / "invalid-checks.txt").read_text(encoding="utf-8").strip()
    if invalid != "INVALID_QUERIES_REJECTED=2/2":
        unexpected += 1

    write_tsv(root / "expected_stirs.tsv", ["scenario_id","stir","bowl_id","expected_value"], expected_stirs)
    write_tsv(root / "expected_queries.tsv", ["scenario_id","bowl_id","latched_order","last_stir_order","expected_next","wrong_last_stir_next","expected_final"], expected_queries)
    summary = {
        "stage":"Stage23/PATCH11_ORDER_AT46_LATCH","scenarios":12,"stir_rounds":144,
        "intermediate_bowl_values":stir_checks,"final_bowl_values":final_checks,
        "latched_order_retained_scenarios":latch_scenarios,"next_bowl_queries":next_checks,
        "last_stir_order_different_scenarios":different_last_orders,
        "wrong_last_stir_order_red":wrong_last_stir_red,"wrong_last_stir_order_match":wrong_last_stir_match,
        "invalid_queries_rejected":invalid,"unexpected":unexpected,
        "acceptance":"STAGE23_POSTSTIR12_AND_LATCH_DIFFERENTIAL_PASS"
    }
    (root / "summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    line = (f"scenarios=12 stir_cells={stir_checks}/864 final_bowls={final_checks}/72 "
            f"latch_retained={latch_scenarios}/12 next_queries={next_checks}/72 "
            f"last_stir_recompute_red={wrong_last_stir_red} match={wrong_last_stir_match} unexpected={unexpected}")
    (root / "summary.txt").write_text(line+"\n",encoding="utf-8")
    print(line)
    if unexpected:
        raise SystemExit(f"Stage23 verification failed: unexpected={unexpected}")
    return summary

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "verify":
        raise SystemExit("usage: stage23_order_at46_patch_oracle.py verify EVIDENCE_DIR")
    verify(Path(sys.argv[2]))
