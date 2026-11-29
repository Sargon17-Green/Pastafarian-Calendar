#!/usr/bin/env python3
"""Independent p81/p82/p520 gap-convolution oracle for the real Clojure date adapter."""
import argparse
import json
import os
from pathlib import Path

from discovery24_inplace_insertion_prefix_qa import (
    P81_SHA256,
    convolution_count,
    rank_trace_convolution,
)

PROJECT_ID = "PC-BRANCH-CLOJURE-DUTCH"
P81_SHARED_COST = 4_995_675
PRODUCTION_BUDGET = 5_000_000


def _compact(result, target, budget):
    if isinstance(result, dict):
        return {key: value for key, value in result.items() if key != "prefix"}
    total, snapshots, work = result
    snapshot = snapshots[target]
    return {
        "status": "PREFIX_CERTIFIED",
        "total_digits": len(str(total)),
        "prefix_length": target,
        "prefix_sha256": snapshot["prefix_sha256"],
        "month_id": snapshot["month_id"],
        "day_in_month": snapshot["day_in_month"],
        "production_shared_cost": snapshot["production_shared_cost"],
        "budget": budget,
        "tested": work["tested"],
        "skipped": work["skipped"],
        "active_groups": work["active_groups"],
        "new_groups": work["new_groups"],
    }


def _case(profile, rank, target, budget):
    result = rank_trace_convolution(profile, rank, target, production_budget=budget)
    return _compact(result, target, budget)


def _edn(value):
    if isinstance(value, dict):
        fields = []
        for key, item in value.items():
            fields.append(":" + str(key).replace("_", "-") + " " + _edn(item))
        return "{ " + " ".join(fields) + " }"
    if isinstance(value, (list, tuple)):
        return "[" + " ".join(_edn(item) for item in value) + "]"
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "nil"
    if isinstance(value, int):
        return str(value) + "N"
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    raise TypeError(type(value))


def main():
    import sys
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(25000)

    parser = argparse.ArgumentParser()
    parser.add_argument("--canonical-input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    data = json.loads(Path(args.canonical_input).read_text(encoding="utf-8"))
    source_sha = data["source_sha"]
    expected_sha = os.environ.get("GITHUB_SHA")
    assert data["project_id"] == PROJECT_ID
    assert expected_sha and source_sha == expected_sha, (source_sha, expected_sha)
    assert data["production_year_matches_normative"] is True
    assert data["production_profile_matches_normative"] is True
    assert data["production_rank_matches_normative"] is True

    profile = tuple(int(value) for value in data["profile"])
    rank_text = str(data["weaving_rank"])
    assert str(data["production_weaving_rank"]) == rank_text
    rank = int(rank_text)
    assert len(profile) == 33 and sum(profile) == 3569
    assert len(rank_text) == 5288

    convolution_count.cache_clear()
    p81 = _case(profile, rank, 81, P81_SHARED_COST)
    assert p81["status"] == "PREFIX_CERTIFIED"
    assert p81["prefix_sha256"] == P81_SHA256
    assert p81["month_id"] == 20 and p81["day_in_month"] == 4
    assert p81["production_shared_cost"] == P81_SHARED_COST

    p81_minus_one = _case(profile, rank, 81, P81_SHARED_COST - 1)
    assert p81_minus_one["status"] == "PRODUCTION_BUDGET_REFUSAL"
    assert p81_minus_one["required_next"] == P81_SHARED_COST
    assert p81_minus_one["budget"] == P81_SHARED_COST - 1

    p82_cap = _case(profile, rank, 82, PRODUCTION_BUDGET)
    p520_cap = _case(profile, rank, 520, PRODUCTION_BUDGET)
    for refused in (p82_cap, p520_cap):
        assert refused["status"] == "PRODUCTION_BUDGET_REFUSAL"
        assert refused["prefix_length"] == 81
        assert refused["refusal_position"] == 82
        assert refused["required_next"] == 5_002_652
        assert refused["budget"] == PRODUCTION_BUDGET
    for key in ("group", "prefix_sha256", "billed_before", "required_next",
                "next_charge", "refusal_position", "prefix_length"):
        assert p82_cap[key] == p520_cap[key], (key, p82_cap, p520_cap)

    oracle = {
        "project_id": PROJECT_ID,
        "source_sha": source_sha,
        "oracle_method": "independent-gap-convolution",
        "profile": list(profile),
        "weaving_rank": rank_text,
        "weaving_total_digits": len(str(data["weaving_total"])),
        "p81": p81,
        "p81_minus_one": p81_minus_one,
        "p82_cap": p82_cap,
        "p520_cap": p520_cap,
        "stage2": "OPEN",
        "stage2_accepted": False,
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(_edn(oracle) + "\n", encoding="utf-8")
    print(json.dumps({
        "result": "PASS_INDEPENDENT_GAP_CONVOLUTION_ORACLE",
        "project_id": PROJECT_ID,
        "source_sha": source_sha,
        "p81": p81,
        "p81_minus_one": p81_minus_one,
        "p82_cap": p82_cap,
        "p520_cap": p520_cap,
        "output": str(output),
        "stage2": "OPEN",
    }, sort_keys=True))


if __name__ == "__main__":
    main()
