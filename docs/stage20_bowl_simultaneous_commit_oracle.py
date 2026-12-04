#!/usr/bin/env python3
"""Independent integer oracle for Stage20 bowl snapshot-vs-sequential commit."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

FOUNDATION_DAY = -15055671
MODULUS = 170141183460469231731687303715884105727

SCENARIOS = (
    ("0", "0"),
    ("0", "1"),
    ("1", "0"),
    ("0", "-1"),
    ("-1", "0"),
    ("-3", "7"),
    ("7", "-3"),
    ("123456789", "-987654321"),
    ("-1000000000000000000", "1000000000000000000"),
    ("1000000000000000000", "-1000000000000000000"),
    ("9223372036854775807", "9223372036854775806"),
    ("-9223372036854775807", "-9223372036854775806"),
)

HIDDEN_COEFF = (
    (3, 4, 6, 8), (5, 7, 10, 12), (7, 10, 14, 16),
    (9, 13, 18, 20), (11, 16, 22, 24), (13, 19, 26, 28),
    (15, 22, 30, 32),
)
HIDDEN_GRIND_STONE = (1, 2, 3, 4, 5, 1, 2)
VISIBLE_GRINDS = (
    (3, 5, 7, 11, 1), (5, 7, 11, 13, 2), (7, 11, 13, 17, 3),
    (11, 13, 17, 19, 4), (13, 17, 19, 23, 5), (17, 19, 23, 29, 1),
    (19, 23, 29, 31, 2), (23, 29, 31, 37, 3), (29, 31, 37, 41, 4),
    (31, 37, 41, 43, 5), (37, 41, 43, 47, 1),
)
BOWL_PRIME = (17, 19, 23, 29, 31, 37)
STIR_STONE_BY_POSITION = (1, 2, 3, 4, 5, 1)

INPUT_HEADER = (
    ["scenario_id", "calc_offset", "target_offset", "calc_day", "target_day",
     "action", "target", "distance", "connection", "direction"]
    + [f"initial_bowl_{b}" for b in range(1, 7)]
    + [f"visible_drop_{i}" for i in range(1, 47)]
)
TRACE_HEADER = [
    "scenario_id", "step", "drop_value", "order", "queried_bowl_id",
    "next_bowl_id", "snapshot_value", "sequential_value", "classification",
]
CANONICAL_HEADER = [
    "scenario_id", "bowl_id", "normative_snapshot_final",
    "snapshot_trace_final", "seeded_final",
]


def normative_save(value: int) -> int:
    return ((value - 1) % MODULUS) + 1


def day_count(day: int) -> int:
    if day == FOUNDATION_DAY:
        return 1
    if day > FOUNDATION_DAY:
        return 2 * (day - FOUNDATION_DAY) + 1
    return 2 * (FOUNDATION_DAY - day)


def work_counts(calculation_day: int, target_day: int) -> tuple[int, int, int, int, int]:
    action = day_count(calculation_day)
    target = day_count(target_day)
    distance = abs(target_day - calculation_day) + 1
    connection = action + target
    direction = 1 if target_day < calculation_day else (2 if target_day == calculation_day else 3)
    return action, target, distance, connection, direction


def build_stones() -> list[list[int]]:
    stones = [[0] * 6 for _ in range(47)]
    stones[1][1:6] = [17, 29, 43, 71, 101]
    for i in range(2, 47):
        old = stones[i - 1]
        stones[i][1] = normative_save(old[1] ** 2 + 3 * old[2] + i)
        stones[i][2] = normative_save(old[2] ** 2 + 5 * old[3] + old[1])
        stones[i][3] = normative_save(old[3] ** 2 + 7 * old[4] + old[2])
        stones[i][4] = normative_save(old[4] ** 2 + 11 * old[5] + old[3])
        stones[i][5] = normative_save(old[5] ** 2 + 13 * old[1] + old[4])
    return stones


def build_hidden_drops(counts: tuple[int, int, int, int, int], stones: list[list[int]]) -> list[int]:
    action, target, distance, connection, direction = counts
    hidden = [0] * 8
    for k in range(1, 8):
        a, b, c, d = HIDDEN_COEFF[k - 1]
        value = action + target * a + distance * b + connection * c + direction * d
        value += sum(stones[k][1:6])
        value = normative_save(value)
        for grind in range(1, 8):
            value = normative_save(
                value * value + 3 * value + stones[k][HIDDEN_GRIND_STONE[grind - 1]] + grind
            )
        hidden[k] = value
    return hidden


def build_visible_drops(
    counts: tuple[int, int, int, int, int],
    stones: list[list[int]],
    hidden: list[int],
) -> list[int]:
    action, target, distance, connection, direction = counts
    visible = [0] * 47

    def timeline_prior(index: int, back: int) -> int:
        slot = index - back
        return visible[slot] if slot >= 1 else hidden[1 - slot]

    for i in range(1, 47):
        p1 = timeline_prior(i, 1)
        p3 = timeline_prior(i, 3)
        p7 = timeline_prior(i, 7)
        value = (
            stones[i][1] * action + stones[i][2] * target
            + stones[i][3] * distance + stones[i][4] * connection
            + stones[i][5] * direction + p1 + 3 * p3 + 5 * p7 + i
        )
        value = normative_save(value)
        for a, b, c, d, stone_kind in VISIBLE_GRINDS:
            value = normative_save(
                value * value + value * a + p1 * b + p3 * c + p7 * d + stones[i][stone_kind]
            )
        visible[i] = value
    return visible


def bowl_order_for_ordinal(one_based_ordinal: int) -> tuple[int, ...]:
    if not 1 <= one_based_ordinal <= 720:
        raise ValueError(f"ordinal outside 1..720: {one_based_ordinal}")
    available = [1, 2, 3, 4, 5, 6]
    rank0 = one_based_ordinal - 1
    result: list[int] = []
    for block in (120, 24, 6, 2, 1, 1):
        choice, rank0 = divmod(rank0, block)
        result.append(available.pop(choice))
    return tuple(result)


def bowl_order_from_drop(drop_value: int) -> tuple[int, ...]:
    return bowl_order_for_ordinal(((drop_value - 1) % 720) + 1)


def initial_bowls(counts: tuple[int, int, int, int, int]) -> list[int]:
    action, target, distance, connection, direction = counts
    bowls = [0] * 7
    for bowl_id in range(1, 7):
        value = (
            action + target * bowl_id + distance + connection + direction
            + BOWL_PRIME[bowl_id - 1] ** 2
        )
        bowls[bowl_id] = normative_save(value * value + bowl_id)
    return bowls


def apply_snapshot(
    initial: list[int], visible: list[int], stones: list[list[int]]
) -> tuple[list[int], list[list[int]]]:
    bowls = initial.copy()
    states: list[list[int]] = []
    for i in range(1, 47):
        drop_value = visible[i]
        order = bowl_order_from_drop(drop_value)
        old = bowls.copy()
        pour = [0] * 7
        pour[1] = normative_save(drop_value * drop_value + stones[i][1] * old[order[0]] + 3 * i)
        pour[2] = normative_save(drop_value * drop_value + stones[i][2] * old[order[1]] + 5 * i)
        pour[3] = normative_save(drop_value * drop_value + stones[i][3] * old[order[2]] + 7 * i)
        next_bowls = [0] * 7
        for position in range(1, 7):
            bowl_id = order[position - 1]
            previous_id = order[(position - 2) % 6]
            next_id = order[position % 6]
            value = (
                old[bowl_id] + 2 * old[previous_id] + 3 * old[next_id]
                + pour[position] + drop_value + stones[i][STIR_STONE_BY_POSITION[position - 1]]
            )
            value = value * value + 5 * old[previous_id] * old[next_id] + i * position
            next_bowls[bowl_id] = normative_save(value)
        bowls = next_bowls
        states.append(bowls.copy())
    return bowls, states


def apply_sequential_seed(
    initial: list[int], visible: list[int], stones: list[list[int]]
) -> tuple[list[int], list[list[int]]]:
    bowls = initial.copy()
    states: list[list[int]] = []
    for i in range(1, 47):
        drop_value = visible[i]
        order = bowl_order_from_drop(drop_value)
        event_start = bowls.copy()
        pour = [0] * 7
        pour[1] = normative_save(drop_value * drop_value + stones[i][1] * event_start[order[0]] + 3 * i)
        pour[2] = normative_save(drop_value * drop_value + stones[i][2] * event_start[order[1]] + 5 * i)
        pour[3] = normative_save(drop_value * drop_value + stones[i][3] * event_start[order[2]] + 7 * i)
        for position in range(1, 7):
            bowl_id = order[position - 1]
            previous_id = order[(position - 2) % 6]
            next_id = order[position % 6]
            value = (
                bowls[bowl_id] + 2 * bowls[previous_id] + 3 * bowls[next_id]
                + pour[position] + drop_value + stones[i][STIR_STONE_BY_POSITION[position - 1]]
            )
            value = value * value + 5 * bowls[previous_id] * bowls[next_id] + i * position
            bowls[bowl_id] = normative_save(value)
        states.append(bowls.copy())
    return bowls, states


def scenario_data(stones: list[list[int]], scenario_id: int, offsets: tuple[str, str]):
    calc_offset, target_offset = offsets
    calculation_day = FOUNDATION_DAY + int(calc_offset)
    target_day = FOUNDATION_DAY + int(target_offset)
    counts = work_counts(calculation_day, target_day)
    hidden = build_hidden_drops(counts, stones)
    visible = build_visible_drops(counts, stones, hidden)
    initial = initial_bowls(counts)
    snapshot_final, snapshot_states = apply_snapshot(initial, visible, stones)
    sequential_final, sequential_states = apply_sequential_seed(initial, visible, stones)
    return {
        "scenario_id": scenario_id, "calc_offset": calc_offset, "target_offset": target_offset,
        "calc_day": calculation_day, "target_day": target_day, "counts": counts,
        "visible": visible, "initial": initial, "snapshot_final": snapshot_final,
        "snapshot_states": snapshot_states, "sequential_final": sequential_final,
        "sequential_states": sequential_states,
    }


def write_tsv(path: Path, header: list[str], rows: list[list[object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def build_expected(out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    stones = build_stones()
    input_rows: list[list[object]] = []
    trace_rows: list[list[object]] = []
    canonical_rows: list[list[object]] = []
    red = match = 0
    event_count = 0
    per_scenario: list[dict[str, int]] = []

    for scenario_id, offsets in enumerate(SCENARIOS, start=1):
        data = scenario_data(stones, scenario_id, offsets)
        counts = data["counts"]
        input_rows.append([
            scenario_id, data["calc_offset"], data["target_offset"],
            data["calc_day"], data["target_day"], *counts,
            *data["initial"][1:7], *data["visible"][1:47],
        ])

        scenario_red = scenario_match = 0
        for step in range(1, 47):
            drop_value = data["visible"][step]
            order = bowl_order_from_drop(drop_value)
            order_text = "".join(str(value) for value in order)
            for bowl_id in range(1, 7):
                next_id = order[(order.index(bowl_id) + 1) % 6]
                snapshot_value = data["snapshot_states"][step - 1][bowl_id]
                sequential_value = data["sequential_states"][step - 1][bowl_id]
                classification = "SEEDED_RED" if snapshot_value != sequential_value else "SEEDED_MATCH"
                if classification == "SEEDED_RED":
                    red += 1
                    scenario_red += 1
                else:
                    match += 1
                    scenario_match += 1
                trace_rows.append([
                    scenario_id, step, drop_value, order_text, bowl_id, next_id,
                    snapshot_value, sequential_value, classification,
                ])
            event_count += 1

        for bowl_id in range(1, 7):
            canonical_rows.append([
                scenario_id, bowl_id, data["snapshot_final"][bowl_id],
                data["snapshot_final"][bowl_id], data["sequential_final"][bowl_id],
            ])
        per_scenario.append({
            "scenario_id": scenario_id, "seeded_red": scenario_red,
            "seeded_match": scenario_match,
            "final_bowl_differences": sum(
                data["snapshot_final"][b] != data["sequential_final"][b] for b in range(1, 7)
            ),
        })

    cells = event_count * 6
    summary = {
        "scenario_count": len(SCENARIOS), "visible_drop_events": event_count,
        "stage19_order_and_next_bowl_checks": cells, "bowl_state_cells": cells,
        "seeded_red": red, "seeded_match": match, "unexpected": 0,
        "per_scenario": per_scenario,
    }
    if (event_count, cells, red, match) != (552, 3312, 3300, 12):
        raise AssertionError(f"unexpected independent-oracle totals: {summary}")
    if any(item["final_bowl_differences"] != 6 for item in per_scenario):
        raise AssertionError(f"each final seeded state must differ in all six bowls: {per_scenario}")

    write_tsv(out_dir / "oracle_inputs.tsv", INPUT_HEADER, input_rows)
    write_tsv(out_dir / "oracle.tsv", TRACE_HEADER, trace_rows)
    write_tsv(out_dir / "oracle_canonical.tsv", CANONICAL_HEADER, canonical_rows)
    for name in ("oracle_inputs.tsv", "oracle.tsv", "oracle_canonical.tsv"):
        summary[name + "_sha256"] = hashlib.sha256((out_dir / name).read_bytes()).hexdigest()
    (out_dir / "oracle_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return summary


def verify(out_dir: Path) -> dict:
    summary = build_expected(out_dir)
    for actual_name, expected_name in (
        ("native_inputs.tsv", "oracle_inputs.tsv"),
        ("native.tsv", "oracle.tsv"),
        ("native_canonical.tsv", "oracle_canonical.tsv"),
    ):
        actual = out_dir / actual_name
        expected = out_dir / expected_name
        if not actual.is_file():
            raise AssertionError(f"missing Native evidence file: {actual_name}")
        if actual.read_bytes() != expected.read_bytes():
            raise AssertionError(f"byte differential failed: {actual_name} != {expected_name}")

    with (out_dir / "native.tsv").open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    if len(rows) != 3312:
        raise AssertionError(f"expected 3312 Native trace rows, got {len(rows)}")
    red = sum(row["classification"] == "SEEDED_RED" for row in rows)
    match = sum(row["classification"] == "SEEDED_MATCH" for row in rows)
    if (red, match) != (3300, 12):
        raise AssertionError(f"unexpected Native classification: RED={red} MATCH={match}")

    with (out_dir / "native_canonical.tsv").open("r", encoding="utf-8", newline="") as handle:
        canonical = list(csv.DictReader(handle, delimiter="\t"))
    if len(canonical) != 72:
        raise AssertionError(f"expected 72 canonical final cells, got {len(canonical)}")
    if any(row["normative_snapshot_final"] != row["snapshot_trace_final"] for row in canonical):
        raise AssertionError("Stage20 snapshot trace does not match NormativeOracle.ApplyVisibleDropsToBowls")

    result = {
        **summary, "native_trace_rows": len(rows), "native_seeded_red": red,
        "native_seeded_match": match, "canonical_final_cells": len(canonical),
        "canonical_snapshot_match": "72/72", "byte_differential": "3/3_FILES_EXACT",
        "acceptance": "STAGE20_DISCOVERY10_NATIVE_DIFFERENTIAL_PASS",
    }
    (out_dir / "summary.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        "scenarios=12 events=552 cells=3312 stage19_next_checks=3312 "
        "seeded_red=3300 seeded_match=12 canonical_final=72/72 "
        "byte_differential=3/3 unexpected=0"
    )
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("generate", "verify"))
    parser.add_argument("evidence_dir", type=Path)
    args = parser.parse_args()
    if args.mode == "generate":
        summary = build_expected(args.evidence_dir)
        print(
            f"oracle_generated scenarios={summary['scenario_count']} "
            f"events={summary['visible_drop_events']} cells={summary['bowl_state_cells']} "
            f"seeded_red={summary['seeded_red']} seeded_match={summary['seeded_match']}"
        )
        return 0
    verify(args.evidence_dir)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"STAGE20_ORACLE_ERROR={type(exc).__name__}: {exc}", file=sys.stderr)
        raise
