#!/usr/bin/env python3
"""Independent Python-integer oracle for Stage22 order-at-drop-46 latching."""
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


def order_from_number(number: int) -> tuple[int, ...]:
    if not 1 <= number <= 720:
        raise ValueError(f"order number outside 1..720: {number}")
    return PERMUTATIONS[number - 1]


def order_from_drop(drop: int) -> tuple[int, ...]:
    return order_from_number(((drop - 1) % 720) + 1)


def next_bowl(order: tuple[int, ...], bowl_id: int) -> int:
    pos = order.index(bowl_id)
    return order[(pos + 1) % 6]


def post_stir_12(initial: dict[int, int]) -> tuple[dict[int, int], tuple[int, ...], list[tuple[int, ...]]]:
    bowls = dict(initial)
    last_order: tuple[int, ...] = ()
    trace: list[tuple[int, ...]] = []
    for stir in range(1, 13):
        old = dict(bowls)
        saved_bowl_sum = save(sum(old.values()) + 149 * stir)
        order_number = ((saved_bowl_sum - 1) % 720) + 1
        order = order_from_number(order_number)
        new: dict[int, int] = {}
        for position, bowl_id in enumerate(order, start=1):
            prev_id = order[(position - 2) % 6]
            next_id = order[position % 6]
            s = (
                old[bowl_id]
                + 3 * old[prev_id]
                + 5 * old[next_id]
                + saved_bowl_sum
                + stir
                + position * position
            )
            x = s * s + 7 * old[prev_id] * old[next_id]
            new[bowl_id] = save(x)
        bowls = new
        last_order = order
        trace.append(order)
    return bowls, last_order, trace


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def verify(root: Path) -> dict[str, int | str]:
    stage20 = root / "stage20-inputs"
    inputs = read_tsv(stage20 / "native_inputs.tsv")
    canonical = read_tsv(stage20 / "native_canonical.tsv")
    native = read_tsv(root / "native.tsv")
    if len(inputs) != 12 or len(canonical) != 72 or len(native) != 72:
        raise SystemExit(
            f"shape mismatch: inputs={len(inputs)} canonical={len(canonical)} native={len(native)}"
        )

    initial_by_scenario: dict[int, dict[int, int]] = {}
    for row in canonical:
        sid = int(row["scenario_id"])
        bowl = int(row["bowl_id"])
        initial_by_scenario.setdefault(sid, {})[bowl] = int(row["normative_snapshot_final"])

    native_by_key = {(int(r["scenario_id"]), int(r["bowl_id"])): r for r in native}
    if len(native_by_key) != 72:
        raise SystemExit("duplicate native scenario/bowl rows")

    expected_rows: list[dict[str, str]] = []
    unexpected = 0
    latch_scenarios = 0
    live_next_checks = 0
    final_bowl_checks = 0
    seeded_red = 0
    seeded_match = 0
    last_stir_order_different_scenarios = 0

    for inp in inputs:
        sid = int(inp["scenario_id"])
        if sid not in initial_by_scenario:
            raise SystemExit(f"missing canonical pre-stir bowls for scenario {sid}")
        latched_order = order_from_drop(int(inp["visible_drop_46"]))
        latched_text = ",".join(map(str, latched_order))
        final_bowls, last_stir_order, _ = post_stir_12(initial_by_scenario[sid])
        last_stir_text = ",".join(map(str, last_stir_order))
        latch_scenarios += 1
        last_stir_order_different_scenarios += int(last_stir_order != latched_order)

        for bowl_id in range(1, 7):
            row = native_by_key[(sid, bowl_id)]
            expected_next = next_bowl(latched_order, bowl_id)
            recomputed_next = next_bowl(last_stir_order, bowl_id)
            pre_stir = initial_by_scenario[sid][bowl_id]
            final_bowl = final_bowls[bowl_id]

            checks = [
                row["latched_order"] == latched_text,
                row["legacy_order"] == latched_text,
                int(row["production_next"]) == expected_next,
                int(row["legacy_next"]) == expected_next,
                int(row["pre_stir_value"]) == pre_stir,
                int(row["final_bowl_value"]) == final_bowl,
            ]
            unexpected += sum(not ok for ok in checks)
            live_next_checks += int(int(row["legacy_next"]) == expected_next)
            final_bowl_checks += int(int(row["final_bowl_value"]) == final_bowl)
            if recomputed_next != expected_next:
                seeded_red += 1
                classification = "RECOMPUTE_RED"
            else:
                seeded_match += 1
                classification = "RECOMPUTE_MATCH"

            expected_rows.append({
                "scenario_id": str(sid),
                "bowl_id": str(bowl_id),
                "latched_order": latched_text,
                "last_stir_order": last_stir_text,
                "next_latched": str(expected_next),
                "next_after_last_stir": str(recomputed_next),
                "pre_stir_value": str(pre_stir),
                "poststir_final_value": str(final_bowl),
                "classification": classification,
            })

    if latch_scenarios != 12 or live_next_checks != 72 or final_bowl_checks != 72:
        raise SystemExit("live legacy path did not cover all scenarios/bowls")
    if last_stir_order_different_scenarios != 12:
        raise SystemExit(
            f"last-stir order unexpectedly equals drop-46 latch in {12-last_stir_order_different_scenarios} scenarios"
        )
    if seeded_red != 61 or seeded_match != 11:
        raise SystemExit(f"unexpected recomputation contrast: RED={seeded_red} MATCH={seeded_match}")
    if unexpected != 0:
        raise SystemExit(f"unexpected native/oracle mismatches={unexpected}")

    with (root / "expected.tsv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(expected_rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(expected_rows)

    summary = {
        "stage": "Stage22/DISCOVERY11_ORDER_AT46_LATCH",
        "scenarios": latch_scenarios,
        "bowl_queries": 72,
        "latched_order_matches": 12,
        "last_stir_order_different_scenarios": last_stir_order_different_scenarios,
        "live_legacy_next_matches": live_next_checks,
        "poststir_final_bowl_matches": final_bowl_checks,
        "recomputed_last_stir_order_red": seeded_red,
        "recomputed_last_stir_order_match": seeded_match,
        "unexpected": unexpected,
        "acceptance": "STAGE22_EXPECTED_RED_AND_LIVE_LEGACY_PATH_PASS",
    }
    (root / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    line = (
        f"scenarios={latch_scenarios} bowls=72 latch=12/12 live_legacy_next=72/72 "
        f"poststir_final=72/72 last_stir_order_diff={last_stir_order_different_scenarios}/12 "
        f"recompute_red={seeded_red} recompute_match={seeded_match} unexpected={unexpected}"
    )
    (root / "summary.txt").write_text(line + "\n", encoding="utf-8")
    print(line)
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "verify":
        raise SystemExit("usage: stage22_order_at46_latch_oracle.py verify EVIDENCE_DIR")
    verify(Path(sys.argv[2]))
