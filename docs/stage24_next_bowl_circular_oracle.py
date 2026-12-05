#!/usr/bin/env python3
"""Independent circular-next-bowl and AskBowl oracle for Stage24."""
from __future__ import annotations
import csv
import json
import sys
from pathlib import Path
from stage23_order_at46_patch_oracle import (
    order_from_drop,
    post_stir_trace,
    read_tsv,
    save,
)

def verify(root: Path) -> dict[str, int | str]:
    stage20 = root / "stage20-inputs"
    inputs = read_tsv(stage20 / "oracle_inputs.tsv")
    canonical = read_tsv(stage20 / "oracle_canonical.tsv")
    native = read_tsv(root / "native.tsv")
    if len(inputs) != 12 or len(canonical) != 72 or len(native) != 72:
        raise SystemExit(
            f"shape mismatch: inputs={len(inputs)} canonical={len(canonical)} native={len(native)}"
        )

    initial_by_scenario: dict[int, dict[int, int]] = {}
    for row in canonical:
        sid = int(row["scenario_id"])
        bid = int(row["bowl_id"])
        initial_by_scenario.setdefault(sid, {})[bid] = int(row["normative_snapshot_final"])

    native_by_key: dict[tuple[int, int], dict[str, str]] = {}
    for row in native:
        key = (int(row["scenario_id"]), int(row["bowl_id"]))
        if key in native_by_key:
            raise SystemExit(f"duplicate native key: {key}")
        native_by_key[key] = row

    unexpected = final_checks = latch_checks = next_checks = ask_checks = 0
    wrong_next_red = wrong_first_red = wrong_direction_red = wrong_stream_red = 0
    wrong_stream_match = 0
    expected_rows: list[dict[str, str]] = []

    for inp in inputs:
        sid = int(inp["scenario_id"])
        initial = initial_by_scenario.get(sid)
        if initial is None or set(initial) != set(range(1, 7)):
            raise SystemExit(f"missing canonical six-bowl snapshot for scenario {sid}")
        trace, _ = post_stir_trace(initial)
        final_bowls = trace[-1]
        order = order_from_drop(int(inp["visible_drop_46"]))
        order_text = ",".join(map(str, order))
        for bid in range(1, 7):
            row = native_by_key.get((sid, bid))
            if row is None:
                unexpected += 1
                continue
            pos = order.index(bid)
            expected_next = order[(pos + 1) % 6]
            seal = 1
            expected_first = save(
                (final_bowls[bid] + seal + 181) ** 2
                + 179 * final_bowls[expected_next] + seal
            )
            direction_number = save(
                (expected_first + seal + 194) ** 2
                + expected_first * 193 + final_bowls[6] * 197
            )
            expected_step = 1 if direction_number % 2 else -1
            checks = [
                int(row["seal"]) == seal,
                row["latched_order"] == order_text,
                int(row["production_next"]) == expected_next,
                int(row["legacy_next"]) == expected_next,
                int(row["queried_value"]) == final_bowls[bid],
                int(row["next_value"]) == final_bowls[expected_next],
                int(row["first"]) == expected_first,
                int(row["direction_step"]) == expected_step,
            ]
            if all(checks):
                final_checks += 1
                latch_checks += 1
                next_checks += 1
                ask_checks += 1
            else:
                unexpected += sum(not check for check in checks)

            # Deliberately wrong linear-clamp control: the final order position
            # points to itself instead of wrapping to position one.
            wrong_next = order[min(pos + 1, 5)]
            wrong_first = save(
                (final_bowls[bid] + seal + 181) ** 2
                + 179 * final_bowls[wrong_next] + seal
            )
            wrong_direction_number = save(
                (wrong_first + seal + 194) ** 2
                + wrong_first * 193 + final_bowls[6] * 197
            )
            wrong_step = 1 if wrong_direction_number % 2 else -1
            if wrong_next != expected_next:
                wrong_next_red += 1
            if wrong_first != expected_first:
                wrong_first_red += 1
            if wrong_step != expected_step:
                wrong_direction_red += 1
            if (wrong_next, wrong_first, wrong_step) != (
                expected_next, expected_first, expected_step
            ):
                wrong_stream_red += 1
            else:
                wrong_stream_match += 1

            expected_rows.append({
                "scenario_id":str(sid),
                "bowl_id":str(bid),
                "order":order_text,
                "expected_next":str(expected_next),
                "wrong_linear_next":str(wrong_next),
                "expected_first":str(expected_first),
                "wrong_linear_first":str(wrong_first),
                "expected_direction_step":str(expected_step),
                "wrong_linear_direction_step":str(wrong_step),
            })

    invalid = (root / "invalid-checks.txt").read_text(encoding="utf-8").splitlines()
    if invalid != ["INVALID_PRODUCTION=2/2", "INVALID_LEGACY=2/2"]:
        unexpected += 1
    if len(native_by_key) != 72:
        unexpected += 1
    if (final_checks, latch_checks, next_checks, ask_checks) != (72, 72, 72, 72):
        unexpected += 1
    if (wrong_next_red, wrong_first_red, wrong_direction_red, wrong_stream_red, wrong_stream_match) != (12, 12, 9, 12, 60):
        unexpected += 1

    with (root / "expected.tsv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "scenario_id","bowl_id","order","expected_next","wrong_linear_next",
                "expected_first","wrong_linear_first","expected_direction_step",
                "wrong_linear_direction_step",
            ],
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(expected_rows)

    summary = {
        "stage":"Stage24/DISCOVERY12_NEXT_BOWL_CIRCULAR",
        "scenarios":12,
        "queries":72,
        "live_legacy_ask_bowl":ask_checks,
        "production_next_bowl":next_checks,
        "final_bowl_values":final_checks,
        "drop46_latch":latch_checks,
        "linear_clamp_next_red":wrong_next_red,
        "linear_clamp_first_red":wrong_first_red,
        "linear_clamp_direction_red":wrong_direction_red,
        "linear_clamp_full_stream_red":wrong_stream_red,
        "linear_clamp_full_stream_match":wrong_stream_match,
        "invalid_production":"2/2",
        "invalid_legacy":"2/2",
        "unexpected":unexpected,
        "acceptance":"STAGE24_EXPECTED_RED_AND_LIVE_LEGACY_PATH_PASS",
    }
    (root / "summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    line = (
        f"scenarios=12 queries=72 production_next={next_checks}/72 "
        f"live_legacy_ask_bowl={ask_checks}/72 final_bowls={final_checks}/72 "
        f"linear_clamp_red={wrong_stream_red} match={wrong_stream_match} "
        f"next_red={wrong_next_red} first_red={wrong_first_red} "
        f"direction_red={wrong_direction_red} unexpected={unexpected}"
    )
    (root / "summary.txt").write_text(line+"\n",encoding="utf-8")
    print(line)
    if unexpected:
        raise SystemExit(f"Stage24 verification failed: unexpected={unexpected}")
    return summary

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "verify":
        raise SystemExit("usage: stage24_next_bowl_circular_oracle.py verify EVIDENCE_DIR")
    verify(Path(sys.argv[2]))
