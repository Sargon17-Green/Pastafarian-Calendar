#!/usr/bin/env python3
"""Verify Post55 prefix correspondence and bounded production-path pilot artifacts.

This verifier runs after MATLAB processes finish. It is not on the production
MATLAB path and does not provide answers to the converter.
"""
from __future__ import annotations

import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
OUT = ROOT / "tablet-output"
SOURCE_SHA = "341927541dccc940bfc5e2b4073c21c647261278"
RSS_LIMIT = 3 * 1024**3
TIME_LIMIT = 10_000.0
EXPECTED_GAPS = ["503", "345", "503", "345"]
ALWAYS_PATCHES = {1, 19, 25, 26}


def read_json(path: Path):
    if not path.is_file():
        raise AssertionError(f"missing evidence file: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def parse_trace(path: Path):
    if not path.is_file():
        raise AssertionError(f"missing trace log: {path}")
    log = path.read_text(encoding="utf-8", errors="replace")
    starts = list(re.finditer(
        r"PILOT_CASE_BEGIN id=(\S+) calculation_day=(-?\d+) target_day=(-?\d+)",
        log,
    ))
    records = []
    for i, start in enumerate(starts):
        stop = re.search(
            rf"PILOT_CASE_END id={re.escape(start.group(1))} seconds=([0-9.]+)",
            log[start.end():],
        )
        if not stop:
            raise AssertionError(f"missing trace end marker for {start.group(1)}")
        end = start.end() + stop.start()
        section = log[start.end():end]
        chain = re.search(
            r"STAGE_54_YEAR_CHAIN_READY GATES=(\d+) SECONDS=([0-9.]+)", section
        )
        lengths = re.search(
            r"STAGE_54_STRUCTURE_LENGTHS_READY SECONDS=([0-9.]+)", section
        )
        weaving = re.search(
            r"STAGE_54_STRUCTURE_WEAVING_READY SECONDS=([0-9.]+)", section
        )
        reverse = re.findall(
            r"STAGE_54_REVERSE_WEAVE POSITION=(\d+)/(\d+) SECONDS=([0-9.]+)",
            section,
        )
        polynomial = re.findall(
            r"QA_PATCH24_POLYNOMIAL_COMPLETE POSITION=(\d+)/(\d+) SECONDS=([0-9.]+) ROUTE=(edge|adjoint)", section
        )
        if path.parent.name == "candidate":
            assert not reverse, "baseline reverse route used by candidate"
            assert len(polynomial) <= 1, "duplicate polynomial terminal marker"
            reverse = [x[:3] for x in polynomial]
        else:
            assert not polynomial, "polynomial route used by baseline"
        structure_begin = re.search(
            r"STAGE_54_STRUCTURE_BEGIN YEAR=(-?\d+) SECONDS=([0-9.]+)",
            section,
        )
        route_seconds = None
        if lengths and weaving:
            route_seconds = max(0.0, float(weaving.group(1)) - float(lengths.group(1)))
        records.append({
            "id": start.group(1),
            "calculation_day": int(start.group(2)),
            "target_day": int(start.group(3)),
            "elapsed_seconds": float(stop.group(1)),
            "cold_structure": bool(structure_begin),
            "structure_year": int(structure_begin.group(1)) if structure_begin else None,
            "gate_count": int(chain.group(1)) if chain else None,
            "gate_chain_seconds": float(chain.group(2)) if chain else None,
            "weave_route_seconds": route_seconds,
            "reverse_unrank_seconds": float(reverse[-1][2]) if reverse else None,
            "reverse_unrank_position": int(reverse[-1][0]) if reverse else None,
            "reverse_unrank_total": int(reverse[-1][1]) if reverse else None,
            "reverse_weave_progress_lines": len(reverse),
            "polynomial_route": polynomial[0][3] if polynomial else None,
        })
    if len(records) != 8:
        raise AssertionError(f"expected 8 traced production calls, got {len(records)}")
    return records


def verify_guard_scars(case: dict, trace: dict, first_id: str):
    case_id = case["id"]
    pattern = r"PATCH 19 rawHit=([01]), guardHit=([01]), recomputed=([01]); physical key nadal year\.number\."
    matches = [m for d in case["diagnostics"] if (m := re.fullmatch(pattern, d))]
    assert len(matches) == 1, (case_id, "guard diagnostic")
    raw, hit, rebuilt = map(int, matches[0].groups())
    assert hit + rebuilt == 1 and hit <= raw, (case_id, "guard flags")
    patches = set(case["patch_ids"])
    observed = {int(x) for x in re.findall(r"PATCH[_ ](\d{1,2})", " ".join(case["branch_trace"]))}
    assert observed == patches, (case_id, "trace patch IDs")
    assert ALWAYS_PATCHES <= patches and (24 in patches) == bool(rebuilt), (case_id, patches)
    assert trace["cold_structure"] == bool(rebuilt), (case_id, "structure trace")
    assert case["legacy_cache_hit"] is bool(raw), (case_id, "raw hit")
    assert case["legacy_cache_producer_executed"] is bool(rebuilt and not raw), (case_id, "legacy producer")
    if rebuilt:
        assert trace["reverse_unrank_position"] == trace["reverse_unrank_total"] and trace["reverse_unrank_total"] > 0, (case_id, "incomplete weaving")
    else:
        assert trace["reverse_weave_progress_lines"] == 0, (case_id, "unexpected warm weaving")
    if case_id == first_id:
        assert (raw, hit, rebuilt) == (0, 0, 1), (case_id, "cold")
    if case_id.endswith("_repeat"):
        assert (raw, hit, rebuilt) == (1, 1, 0), (case_id, "warm")


def verify_variant(name: str, expected: dict):
    folder = OUT / name
    result = read_json(folder / "result.json")
    gate = read_json(folder / "gate-timing.json")
    watch = read_json(folder / "watch.json")
    trace = parse_trace(folder / "trace.log")

    assert result["source_sha"] == SOURCE_SHA
    assert gate["source_sha"] == SOURCE_SHA
    assert result["source_only_path_pass"] is True
    assert gate["source_only_path_pass"] is True
    assert result["variant"] == name
    assert len(result["valid_cases"]) == len(expected["cases"]) == 8

    expected_by_id = {c["id"]: c for c in expected["cases"]}
    valid_by_id = {c["id"]: c for c in result["valid_cases"]}
    assert set(valid_by_id) == set(expected_by_id)

    trace_by_id = {x["id"]: x for x in trace}
    assert len(trace_by_id) == 8 and set(trace_by_id) == set(expected_by_id)
    for case_id, case in valid_by_id.items():
        exp = expected_by_id[case_id]
        assert case["calculation_day"] == exp["calculation_day"]
        assert case["target_day"] == exp["target_day"]
        assert case["fields"] == exp["fields"], (name, case_id, case["fields"], exp["fields"])
        assert len(case["fields"]) == 5
        verify_guard_scars(case, trace_by_id[case_id], expected["cases"][0]["id"])

    invalid = result["invalid_cases"]
    assert len(invalid) == 4
    assert all(x["error_identifier"] == "Pastafari:Validation:IntegerInput" for x in invalid)
    assert result["public_wrapper_fields"] == expected["cases"][0]["fields"]

    assert gate["gaps"] == EXPECTED_GAPS
    assert len(gate["seconds"]) == 4 and all(float(x) > 0 for x in gate["seconds"])

    assert watch["reason"] is None, (name, watch)
    assert type(watch["samples"]) is int and watch["samples"] > 0, (name, watch)
    assert type(watch["pid"]) is int and watch["pid"] > 0, (name, watch)
    assert 0 < int(watch["peak_sampled_matlab_tree_rss_bytes"]), (name, watch)
    assert int(watch["peak_sampled_matlab_tree_rss_bytes"]) <= RSS_LIMIT, (name, watch)
    assert float(watch["seconds"]) <= TIME_LIMIT, (name, watch)

    cold = [x for x in trace if x["cold_structure"]]
    warm = [x for x in trace if not x["cold_structure"]]
    assert cold and warm, (name, trace)
    assert any(x["reverse_unrank_seconds"] is not None for x in cold), (name, trace)
    assert any(x["gate_count"] is not None for x in trace), (name, trace)

    return {
        "result": result,
        "gate": gate,
        "watch": watch,
        "trace": trace,
        "cold_cases": cold,
        "warm_cases": warm,
        "median_full_call_seconds": statistics.median(
            float(x["elapsed_seconds"]) for x in result["valid_cases"]
        ),
        "median_cold_call_seconds": statistics.median(
            float(x["elapsed_seconds"]) for x in cold
        ),
        "median_warm_call_seconds": statistics.median(
            float(x["elapsed_seconds"]) for x in warm
        ),
        "median_direct_gate_seconds": statistics.median(
            float(x) for x in gate["seconds"]
        ),
    }


def main():
    prefix = read_json(OUT / "prefix-correspondence.json")
    expected = read_json(OUT / "expected.json")
    manifest = read_json(OUT / "manifest.json")

    assert prefix["pass"] is True
    assert prefix["source_sha"] == SOURCE_SHA
    assert prefix["source_only_path_pass"] is True
    assert prefix["family_count"] == 115
    assert prefix["word_count"] == 1408
    assert prefix["prefix_interval_count"] > 0
    assert prefix["polynomial_and_adjoint_sampled_ranks"] == prefix["sampled_reverse_unranks"] == 255
    assert prefix["prefix_interval_count"] == 6778

    assert expected["source_sha"] == SOURCE_SHA
    assert expected["oracle_process_only"] is True
    assert expected["oracle_path_isolated"] is True
    assert len(expected["cases"]) == 8

    baseline = verify_variant("baseline", expected)
    candidate = verify_variant("candidate", expected)
    assert all(x["polynomial_route"] in ("edge", "adjoint") for x in candidate["cold_cases"])
    assert all(x["polynomial_route"] is None for x in candidate["warm_cases"])
    assert any(x["polynomial_route"] == "adjoint" for x in candidate["cold_cases"]), "adjoint interior route not exercised"
    assert manifest["source"] == SOURCE_SHA and manifest["overlay"] == "PATCH24_POLYNOMIAL_ONLY"

    base_by_id = {x["id"]: x for x in baseline["result"]["valid_cases"]}
    cand_by_id = {x["id"]: x for x in candidate["result"]["valid_cases"]}
    for case_id in base_by_id:
        assert base_by_id[case_id]["fields"] == cand_by_id[case_id]["fields"]
        assert base_by_id[case_id]["branch_trace"] == cand_by_id[case_id]["branch_trace"], case_id
        assert base_by_id[case_id]["patch_ids"] == cand_by_id[case_id]["patch_ids"], case_id
        assert base_by_id[case_id]["legacy_cache_hit"] == cand_by_id[case_id]["legacy_cache_hit"], case_id
        assert base_by_id[case_id]["legacy_cache_producer_executed"] == cand_by_id[case_id]["legacy_cache_producer_executed"], case_id

    base_cold = baseline["median_cold_call_seconds"]
    cand_cold = candidate["median_cold_call_seconds"]
    base_all = baseline["median_full_call_seconds"]
    cand_all = candidate["median_full_call_seconds"]
    cold_speedup = base_cold / cand_cold if cand_cold else None
    full_speedup = base_all / cand_all if cand_all else None
    measurable_savings = bool(
        (cold_speedup is not None and cold_speedup >= 1.01)
        or (full_speedup is not None and full_speedup >= 1.01)
    )

    summary = {
        "project_id": "PC-BRANCH-MATLAB-POLSKI",
        "source_sha": SOURCE_SHA,
        "qa_manifest_source_lock": manifest.get("source"),
        "prefix_correspondence": {
            "families": prefix["family_count"],
            "words": prefix["word_count"],
            "prefix_intervals": prefix["prefix_interval_count"],
            "sampled_reverse_unranks": prefix["sampled_reverse_unranks"],
            "pass": True,
        },
        "oracle": {
            "process_separate_from_runtime": True,
            "case_count": len(expected["cases"]),
            "five_field_oracle_pass": True,
        },
        "baseline": {
            "median_full_call_seconds": baseline["median_full_call_seconds"],
            "median_cold_call_seconds": base_cold,
            "median_warm_call_seconds": baseline["median_warm_call_seconds"],
            "median_direct_gate_seconds": baseline["median_direct_gate_seconds"],
            "cold_case_count": len(baseline["cold_cases"]),
            "warm_case_count": len(baseline["warm_cases"]),
            "watch": baseline["watch"],
            "trace": baseline["trace"],
        },
        "candidate": {
            "median_full_call_seconds": candidate["median_full_call_seconds"],
            "median_cold_call_seconds": cand_cold,
            "median_warm_call_seconds": candidate["median_warm_call_seconds"],
            "median_direct_gate_seconds": candidate["median_direct_gate_seconds"],
            "cold_case_count": len(candidate["cold_cases"]),
            "warm_case_count": len(candidate["warm_cases"]),
            "watch": candidate["watch"],
            "trace": candidate["trace"],
        },
        "candidate_cold_speedup": cold_speedup,
        "candidate_full_path_speedup": full_speedup,
        "measurable_production_savings": measurable_savings,
        "production_adopted": False,
        "candidate_verdict": (
            "ELIGIBLE_FOR_FURTHER_REVIEW_NOT_ADOPTED"
            if measurable_savings
            else "KEEP_QA_ONLY_NO_MEASURABLE_FULL_PATH_SAVINGS"
        ),
        "candidate_algorithm": "PATCH24_POLYNOMIAL_ONLY",
        "historical_tablet_gate_profile_reference": {
            "run_id": 46512968378,
            "job_id": 142180902808,
            "artifact_id": 15422349393,
            "questions": 4,
            "direct_route_edges_per_question": 9,
        },
        "pass": True,
    }
    target = OUT / "production-pilot-summary.json"
    target.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
