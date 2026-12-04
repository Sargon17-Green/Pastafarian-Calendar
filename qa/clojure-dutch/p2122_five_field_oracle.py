#!/usr/bin/env python3
"""Independent P2122 five-field oracle: normative Clojure input plus two Python prefix decompositions."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(25000)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import discovery24_inplace_insertion_prefix_qa as reference

PROJECT_ID = "PC-BRANCH-CLOJURE-DUTCH"
ROOT_SHA = "c0c08ac89c8faaaf589d1b3e076fe1e96405f2ad7172a15efa9d028fb43fb6f8"
PROFILE_SHA = "6d64022344c04935e6423aa6f96b285098d35b9b5ecb4b8c57a4c7149773a134"
RANK_SHA = "160ca5c4a8ee5d0ec29c583a0d7ab91a71d8be4b7dc4c139ebaae066596dcff3"
PREFIX_CAP = 13056276
LEGACY_CAP = 5000000
WRITE_LIMIT = 11000000
EXPECTED_PROFILE = (
    115,108,119,109,106,81,115,114,117,120,98,52,81,97,121,97,115,96,107,
    61,106,115,119,39,84,103,115,107,55,119,97,50,122,110,81,54,101,83,
    88,40,25,77,98,122,105
)

def digest(text):
    return sha256(text.encode("ascii")).hexdigest()

def trace_convolution(profile, ordinal, target, production_budget=None):
    root = (tuple(profile), 0, 0)
    total = reference.convolution_count(root)
    if not (1 <= ordinal <= total):
        raise ValueError("rank outside convolution language")
    state = dict(reference.moves(root))[1]
    rank = ordinal
    prefix = [1]
    billed = tested = skipped = active_groups = new_groups = 0
    while len(prefix) < target:
        counts, opened, closed = state
        legal = list(reference.moves(state))
        active = [(letter, child) for letter, child in legal if letter <= opened]
        new = [(letter, child) for letter, child in legal if letter == opened + 1]
        found = False
        if active:
            charge = reference.production_charge(counts, opened)
            if production_budget is not None and billed + charge > production_budget:
                return dict(status="PRODUCTION_BUDGET_REFUSAL", prefix=prefix,
                            prefix_length=len(prefix), billed_before=billed,
                            required_next=billed + charge, next_charge=charge,
                            refusal_position=len(prefix) + 1, group="ACTIVE",
                            tested=tested, skipped=skipped)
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
            if production_budget is not None and billed + charge > production_budget:
                return dict(status="PRODUCTION_BUDGET_REFUSAL", prefix=prefix,
                            prefix_length=len(prefix), billed_before=billed,
                            required_next=billed + charge, next_charge=charge,
                            refusal_position=len(prefix) + 1, group="NEW",
                            tested=tested, skipped=skipped)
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
    return dict(status="PREFIX_CERTIFIED", total=total, prefix=prefix,
                billed=billed, tested=tested, skipped=skipped,
                active_groups=active_groups, new_groups=new_groups)

def compare_refusals(a, b, expected_length, expected_next, expected_position):
    fields = ("status", "prefix_length", "billed_before", "required_next",
              "next_charge", "refusal_position", "group")
    assert all(a.get(k) == b.get(k) for k in fields), (a, b)
    assert a["status"] == "PRODUCTION_BUDGET_REFUSAL"
    assert a["prefix_length"] == expected_length
    assert a["required_next"] == expected_next
    assert a["refusal_position"] == expected_position

def edn(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "nil"
    if isinstance(value, str):
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(value, (list, tuple)):
        return "[" + " ".join(edn(x) for x in value) + "]"
    if isinstance(value, dict):
        return "{" + " ".join(":" + str(k) + " " + edn(v) for k, v in value.items()) + "}"
    return str(value)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--edn-output", required=True)
    args = parser.parse_args()
    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    profile = tuple(data["profile"])
    rank_text = data["weaving_rank"]
    rank = int(rank_text)
    total = int(data["weaving_total"])
    position = int(data["position"])
    assert data["project_id"] == PROJECT_ID
    assert data["source_sha"] and len(data["source_sha"]) == 40
    assert data["calculation_day"] == -15055671
    assert data["target_day"] == -15055581
    assert data["year"] == 5000 and data["open_gate_day"] == -15057703
    assert data["close_gate_day"] == -15053459
    assert data["month_count"] == 45 and data["year_days"] == 4244
    assert position == 2122 and data["search_budget"] == 128
    assert profile == EXPECTED_PROFILE
    assert digest(",".join(map(str, profile))) == PROFILE_SHA == data["profile_sha256"]
    assert digest(rank_text) == RANK_SHA == data["rank_sha256"]
    assert digest(str(total)) == ROOT_SHA == data["root_sha256"]
    assert len(str(total)) == 6765 and total.bit_length() == 22470
    assert len(rank_text) == 6764
    assert len(data["month_name_indices"]) == 45

    # First decomposition: descending in-place insertion DP.
    reference.suffix_count_inplace.cache_clear()
    reference.tail_factor_inplace.cache_clear()
    reference.CELL_WRITES = 0
    reference.CELL_LIMIT = WRITE_LIMIT
    inplace = reference.rank_trace_inplace(profile, rank, position,
                                           production_budget=PREFIX_CAP)
    assert inplace["status"] == "PREFIX_CERTIFIED"
    assert inplace["total"] == total
    assert inplace["billed"] == PREFIX_CAP
    assert inplace["dp_cell_writes"] == 9918997
    assert len(inplace["prefix"]) == position

    # Second decomposition: gap convolution with independent suffix counts.
    reference.convolution_count.cache_clear()
    reference.gap_factor.cache_clear()
    convolution = trace_convolution(profile, rank, position, PREFIX_CAP)
    assert convolution["status"] == "PREFIX_CERTIFIED"
    assert convolution["total"] == total
    assert convolution["billed"] == PREFIX_CAP
    assert convolution["prefix"] == inplace["prefix"]

    prefix = inplace["prefix"]
    prefix_sha = digest(",".join(map(str, prefix)))
    month_id = prefix[-1]
    day_in_month = prefix.count(month_id)
    assert month_id == 33 and day_in_month == 68

    # Both decompositions independently agree on the exact one-under refusal.
    reference.CELL_WRITES = 0
    minus_one_inplace = reference.rank_trace_inplace(profile, rank, position,
                                                     production_budget=PREFIX_CAP - 1)
    minus_one_convolution = trace_convolution(profile, rank, position, PREFIX_CAP - 1)
    compare_refusals(minus_one_inplace, minus_one_convolution, 2121,
                     PREFIX_CAP, 2122)

    # Preserve the original five-million refusal boundary.
    reference.CELL_WRITES = 0
    legacy_inplace = reference.rank_trace_inplace(profile, rank, position,
                                                  production_budget=LEGACY_CAP)
    legacy_convolution = trace_convolution(profile, rank, position, LEGACY_CAP)
    compare_refusals(legacy_inplace, legacy_convolution, 18, 5061345, 19)

    month_name_index = data["month_name_indices"][month_id - 1]
    normative_fields = [
        data["year"], data["cutlet_name_index"], data["day_in_cutlet"],
        month_name_index, day_in_month
    ]
    assert all(isinstance(x, int) for x in normative_fields)
    result = {
        "project_id": PROJECT_ID,
        "source_sha": data["source_sha"],
        "five_field_oracle": True,
        "oracle_kind": "independent-normative-plus-two-prefix-decompositions",
        "calculation_day": data["calculation_day"],
        "target_day": data["target_day"],
        "year": data["year"],
        "open_gate_day": data["open_gate_day"],
        "close_gate_day": data["close_gate_day"],
        "month_count": data["month_count"],
        "year_days": data["year_days"],
        "position": position,
        "profile": list(profile),
        "profile_sha256": PROFILE_SHA,
        "rank_sha256": RANK_SHA,
        "root_sha256": ROOT_SHA,
        "weaving_total_digits": len(str(total)),
        "prefix_sha256": prefix_sha,
        "month_id": month_id,
        "day_in_month": day_in_month,
        "billed": inplace["billed"],
        "dp_cell_writes": inplace["dp_cell_writes"],
        "normative_fields": normative_fields,
        "legacy_refusal": {k: legacy_inplace[k] for k in
                           ("prefix_length","billed_before","required_next",
                            "next_charge","refusal_position","group")},
        "minus_one_refusal": {k: minus_one_inplace[k] for k in
                              ("prefix_length","billed_before","required_next",
                               "next_charge","refusal_position","group")},
        "inplace": {"tested": inplace["tested"], "skipped": inplace["skipped"],
                    "active_groups": inplace["active_groups"],
                    "new_groups": inplace["new_groups"]},
        "convolution": {"tested": convolution["tested"], "skipped": convolution["skipped"],
                        "active_groups": convolution["active_groups"],
                        "new_groups": convolution["new_groups"]},
        "independent_decompositions_match": True,
        "stage2": "OPEN",
        "stage2_accepted": False
    }
    Path(args.output).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    edn_result = {
        "project-id": PROJECT_ID,
        "source-sha": data["source_sha"],
        "five-field-oracle?": True,
        "oracle-kind": "independent-normative-plus-two-prefix-decompositions",
        "profile": list(profile),
        "profile-sha256": PROFILE_SHA,
        "rank-sha256": RANK_SHA,
        "root-sha256": ROOT_SHA,
        "prefix-sha256": prefix_sha,
        "month-id": month_id,
        "day-in-month": day_in_month,
        "billed": inplace["billed"],
        "dp-cell-writes": inplace["dp_cell_writes"],
        "normative-fields": normative_fields,
        "legacy-refusal": {
            "prefix-length": legacy_inplace["prefix_length"],
            "billed-before": legacy_inplace["billed_before"],
            "required-next": legacy_inplace["required_next"],
            "next-charge": legacy_inplace["next_charge"],
            "refusal-position": legacy_inplace["refusal_position"],
            "group": ":" + legacy_inplace["group"]
        },
        "minus-one-refusal": {
            "prefix-length": minus_one_inplace["prefix_length"],
            "billed-before": minus_one_inplace["billed_before"],
            "required-next": minus_one_inplace["required_next"],
            "next-charge": minus_one_inplace["next_charge"],
            "refusal-position": minus_one_inplace["refusal_position"],
            "group": ":" + minus_one_inplace["group"]
        },
        "inplace": result["inplace"],
        "convolution": result["convolution"],
        "independent-decompositions-match?": True,
        "stage2": ":OPEN",
        "stage2-accepted?": False
    }
    text = edn(edn_result)
    text = text.replace('"' + ":" + legacy_inplace["group"] + '"', ":" + legacy_inplace["group"])
    text = text.replace('"' + ":" + minus_one_inplace["group"] + '"', ":" + minus_one_inplace["group"])
    text = text.replace('":OPEN"', ":OPEN")
    Path(args.edn_output).write_text(text + "\n", encoding="utf-8")
    print("P2122_FIVE_FIELD_ORACLE PASS", prefix_sha, normative_fields,
          "legacy-next", legacy_inplace["required_next"],
          "minus-one-next", minus_one_inplace["required_next"])

if __name__ == "__main__":
    main()

