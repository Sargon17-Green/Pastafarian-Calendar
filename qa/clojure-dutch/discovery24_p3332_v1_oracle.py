#!/usr/bin/env python3
"""Independent p3332 gap-convolution and in-place insertion budget oracles."""
import argparse
import json
import os
from pathlib import Path
import sys

import discovery24_alternative_date_p81_oracle as gap
import discovery24_inplace_insertion_prefix_qa as reference

PROJECT_ID = "PC-BRANCH-CLOJURE-DUTCH"
POSITION = 3332
CAP = 8_579_804
LEGACY_CAP = 5_000_000
EXPECTED_PROFILE_SHA256 = "b290832a92b40ad3233d5c13d7ea73b8e891d22a5a98c7d756d3febe29df35c9"
EXPECTED_RANK_SHA256 = "cbae80b00460b3032e1ecb803ed6310750fded100208a6440977cd802c51c819"
EXPECTED_PREFIX_SHA256 = "1ac0ecade1ffc8a722df5307ecf4836bd3a511db60aca4678035c31148d02d37"
EXPECTED_LEGACY_PREFIX_SHA256 = "4d650e4cc4d56f25f8236c377f14a91e36a0a3c06237e7b61f3954853e8de062"


def sha256(text):
    return reference.sha256(text.encode("ascii")).hexdigest()


def reset_caches():
    reference.tail_factor_inplace.cache_clear()
    reference.suffix_count_inplace.cache_clear()
    reference.gap_factor.cache_clear()
    reference.convolution_count.cache_clear()
    reference.CELL_WRITES = 0
    reference.CELL_LIMIT = 11_000_000


def run_gap(profile, rank, target, budget):
    reset_caches()
    return gap.rank_trace_convolution_budget(profile, rank, target, budget)


def compact_inplace(result, writes):
    prefix = result.get("prefix") or []
    prefix_digest = sha256(",".join(map(str, prefix))) if prefix else None
    month_id = prefix[-1] if prefix else None
    return {
        "status": result.get("status"),
        "prefix_length": result.get("prefix_length"),
        "prefix_sha256": prefix_digest,
        "month_id": month_id,
        "day_in_month": prefix.count(month_id) if month_id is not None else None,
        "billed": result.get("billed"),
        "billed_before": result.get("billed_before"),
        "next_charge": result.get("next_charge"),
        "required_next": result.get("required_next"),
        "refusal_position": result.get("refusal_position"),
        "group": result.get("group"),
        "budget": result.get("budget"),
        "dp_cell_writes": result.get("dp_cell_writes", writes),
    }


def run_inplace(profile, rank, target, budget):
    reset_caches()
    result = reference.rank_trace_inplace(
        profile, rank, target, production_budget=budget
    )
    return compact_inplace(result, reference.CELL_WRITES)


def assert_refusal_pair(gap_result, inplace_result, expected_position,
                        expected_prefix_length, expected_required):
    assert gap_result["status"] == "PRODUCTION_BUDGET_REFUSAL", gap_result
    assert inplace_result["status"] == "PRODUCTION_BUDGET_REFUSAL", inplace_result
    for key in ("prefix_length", "refusal_position", "billed_before",
                "next_charge", "required_next", "prefix_sha256"):
        assert gap_result[key] == inplace_result[key], (key, gap_result, inplace_result)
    assert str(gap_result.get("group", "")).lower() == str(inplace_result.get("group", "")).lower()
    assert gap_result["refusal_position"] == expected_position, gap_result
    assert gap_result["prefix_length"] == expected_prefix_length, gap_result
    assert gap_result["required_next"] == expected_required, gap_result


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
    assert int(data["calculation_day"]) == -15055694
    assert int(data["target_day"]) == -15055694
    assert int(data["year"]) == 5000
    assert int(data["open_gate_day"]) == -15059026
    assert int(data["close_gate_day"]) == -15055326
    assert int(data["search_budget"]) == 128
    assert int(data["month_count"]) == 41
    assert int(data["year_days"]) == 3700
    assert int(data["position"]) == POSITION

    profile = tuple(int(value) for value in data["profile"])
    rank_text = str(data["weaving_rank"])
    assert str(data["production_weaving_rank"]) == rank_text
    rank = int(rank_text)
    profile_sha = sha256(",".join(map(str, profile)))
    rank_sha = sha256(rank_text)
    assert len(profile) == 41 and sum(profile) == 3700
    assert len(rank_text) == 5704 and rank.bit_length() == 18946
    assert profile_sha == EXPECTED_PROFILE_SHA256
    assert rank_sha == EXPECTED_RANK_SHA256
    assert data["profile_sha256"] == profile_sha
    assert data["rank_sha256"] == rank_sha

    frame = (
        '{"profile":[' + ",".join(map(str, profile)) +
        '],"p":3332,"rank":"' + rank_text + '"}'
    ).encode("ascii")
    assert len(frame) == 5879
    assert [len(frame[:4096]), len(frame[4096:])] == [4096, 1783]

    # Two independent decompositions: gap convolution and in-place insertion.
    success = run_gap(profile, rank, POSITION, CAP)
    inplace_success = run_inplace(profile, rank, POSITION, CAP)
    assert success["status"] == "PREFIX_CERTIFIED", success
    assert inplace_success["status"] == "PREFIX_CERTIFIED", inplace_success
    assert success["production_shared_cost"] == CAP
    assert inplace_success["billed"] == CAP
    assert success["prefix_sha256"] == EXPECTED_PREFIX_SHA256
    assert inplace_success["prefix_sha256"] == EXPECTED_PREFIX_SHA256
    assert success["month_id"] == 17 and success["day_in_month"] == 110
    assert inplace_success["month_id"] == 17 and inplace_success["day_in_month"] == 110
    assert inplace_success["dp_cell_writes"] == 6_018_028

    minus_one = run_gap(profile, rank, POSITION, CAP - 1)
    inplace_minus_one = run_inplace(profile, rank, POSITION, CAP - 1)
    assert_refusal_pair(minus_one, inplace_minus_one, POSITION, POSITION - 1, CAP)

    legacy_refusal = run_gap(profile, rank, POSITION, LEGACY_CAP)
    inplace_legacy_refusal = run_inplace(profile, rank, POSITION, LEGACY_CAP)
    assert_refusal_pair(legacy_refusal, inplace_legacy_refusal, 28, 27, 5_020_237)
    assert legacy_refusal["billed_before"] == 4_946_776
    assert legacy_refusal["next_charge"] == 73_461
    assert legacy_refusal["prefix_sha256"] == EXPECTED_LEGACY_PREFIX_SHA256

    oracle = {
        "project_id": PROJECT_ID,
        "source_sha": source_sha,
        "oracle_method": "independent-gap-convolution-and-in-place-insertion",
        "position": POSITION,
        "profile": list(profile),
        "profile_sha256": profile_sha,
        "rank_sha256": rank_sha,
        "success": success,
        "inplace_success": inplace_success,
        "minus_one": minus_one,
        "inplace_minus_one": inplace_minus_one,
        "legacy_refusal": legacy_refusal,
        "inplace_legacy_refusal": inplace_legacy_refusal,
        "stage2": "OPEN",
    }
    Path(args.output).write_text(gap._edn(oracle) + "\n", encoding="utf-8")
    print(
        "P3332_V1_INDEPENDENT_ORACLES_PASS",
        "position=", POSITION,
        "cost=", CAP,
        "prefix_sha256=", EXPECTED_PREFIX_SHA256,
        "dp_cell_writes=", inplace_success["dp_cell_writes"],
        "legacy_first_refusal=", legacy_refusal["refusal_position"],
        "source_sha=", source_sha,
    )


if __name__ == "__main__":
    main()
