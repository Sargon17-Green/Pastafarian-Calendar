#!/usr/bin/env python3
"""Independent gap-convolution budget oracle for the production date adapter."""
import argparse
import json
import os
from pathlib import Path
import sys

import discovery24_inplace_insertion_prefix_qa as reference

PROJECT_ID = "PC-BRANCH-CLOJURE-DUTCH"
P81_SHARED_COST = 4_995_675
PRODUCTION_BUDGET = 5_000_000
P81_SHA256 = reference.P81_SHA256


def rank_trace_convolution_budget(profile, ordinal, target, budget):
    if len(profile) < 2 or any(amount < 2 for amount in profile):
        raise ValueError("invalid initial profile")
    if not (1 <= target <= sum(profile)):
        raise ValueError("invalid target position")
    root = (tuple(profile), 0, 0)
    total = reference.convolution_count(root)
    if not (1 <= ordinal <= total):
        raise ValueError("ordinal outside profile family")
    state = dict(reference.moves(root))[1]
    rank = ordinal
    prefix = [1]
    billed = tested = skipped = active_groups = new_groups = 0

    def refusal(charge, group):
        return {
            "status": "PRODUCTION_BUDGET_REFUSAL",
            "prefix": prefix.copy(),
            "prefix_length": len(prefix),
            "prefix_sha256": reference.sha256(",".join(map(str, prefix)).encode("ascii")).hexdigest(),
            "month_id": prefix[-1],
            "day_in_month": prefix.count(prefix[-1]),
            "billed_before": billed,
            "required_next": billed + charge,
            "next_charge": charge,
            "refusal_position": len(prefix) + 1,
            "group": group,
            "budget": budget,
            "tested": tested,
            "skipped": skipped,
        }

    while len(prefix) < target:
        counts, opened, closed = state
        legal = list(reference.moves(state))
        active = [(letter, child) for letter, child in legal if letter <= opened]
        new = [(letter, child) for letter, child in legal if letter == opened + 1]
        found = False
        if active:
            charge = reference.production_charge(counts, opened)
            if billed + charge > budget:
                return refusal(charge, "ACTIVE")
            billed += charge
            active_groups += 1
            for letter, child in active:
                block = reference.convolution_count(child)
                tested += 1
                if rank > block:
                    rank -= block
                    skipped += 1
                else:
                    prefix.append(letter)
                    state = child
                    found = True
                    break
        if not found and new:
            charge = 1 + (len(profile) - opened - 1) * sum(counts)
            if billed + charge > budget:
                return refusal(charge, "NEW")
            billed += charge
            new_groups += 1
            letter, child = new[0]
            block = reference.convolution_count(child)
            tested += 1
            if rank > block:
                raise AssertionError("new candidate block is too small")
            prefix.append(letter)
            state = child
            found = True
        if not found:
            raise AssertionError(("no legal candidate", len(prefix), rank))
    return {
        "status": "PREFIX_CERTIFIED",
        "total_digits": len(str(total)),
        "prefix_length": target,
        "prefix_sha256": reference.sha256(",".join(map(str, prefix)).encode("ascii")).hexdigest(),
        "month_id": prefix[-1],
        "day_in_month": prefix.count(prefix[-1]),
        "production_shared_cost": billed,
        "budget": budget,
        "tested": tested,
        "skipped": skipped,
        "active_groups": active_groups,
        "new_groups": new_groups,
    }


def _edn(value):
    if isinstance(value, dict):
        return "{ " + " ".join(":" + str(k).replace("_", "-") + " " + _edn(v)
                               for k, v in value.items()) + " }"
    if isinstance(value, (list, tuple)):
        return "[" + " ".join(_edn(v) for v in value) + "]"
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

    reference.convolution_count.cache_clear()
    reference.gap_factor.cache_clear()
    p81 = rank_trace_convolution_budget(profile, rank, 81, P81_SHARED_COST)
    assert p81["status"] == "PREFIX_CERTIFIED"
    assert p81["prefix_sha256"] == P81_SHA256
    assert p81["month_id"] == 20 and p81["day_in_month"] == 4
    assert p81["production_shared_cost"] == P81_SHARED_COST

    p81_minus_one = rank_trace_convolution_budget(profile, rank, 81, P81_SHARED_COST - 1)
    assert p81_minus_one["status"] == "PRODUCTION_BUDGET_REFUSAL"
    assert p81_minus_one["required_next"] == P81_SHARED_COST
    assert p81_minus_one["budget"] == P81_SHARED_COST - 1

    p82_cap = rank_trace_convolution_budget(profile, rank, 82, PRODUCTION_BUDGET)
    p520_cap = rank_trace_convolution_budget(profile, rank, 520, PRODUCTION_BUDGET)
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
