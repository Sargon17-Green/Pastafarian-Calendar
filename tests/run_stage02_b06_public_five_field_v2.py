#!/usr/bin/env python3
"""Build a fresh QA-only B06 candidate and run the five-public-field Native differential."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))

import run_stage02_b06_boundary_qa as base

PROJECT = "PC-BRANCH-WAT-SPANISH"
BRANCH = "WAT+Español"
MANIFEST_REL = "candidates/option-b/b06_public_five_field_v2.json"
MANIFEST_BLOB = "47916312dd2c4063a33f60ee93cdcb4274841950"
EXPECTED_LABELS = [
    "previous-close",
    "current-open+1",
    "current-close",
    "next-open+1",
    "historical-closing+1-year5001",
]
HISTORICAL_FAILURE = {
    "source_run_id": 46741817438,
    "source_artifact_id": 15538077087,
    "source_wasm_sha256": "09df98e5da566bd1b9b42c73a9b11c425c681ec02f4d44f996d7abccc4b84be5",
    "target_day": -15053458,
    "expected_fields": ["5001", 9, 1, 41, 1],
}
PRIOR_FULL_PASS = {
    "run_id": 47361555968,
    "job_id": 145140152797,
    "artifact_id": 15855767846,
    "head_sha": "7abdb52e78bca9c8b245229d829159ea1b3a7f11",
    "artifact_sha256": "377d57e94b0a8b5752ad61eddd54f65e931454b35b0af96415e0f0efe1983f12",
    "cases": 4,
    "full_weave_bytes_compared": 72724,
    "native_elapsed_seconds": 15.995322,
    "native_peak_sampled_rss_bytes": 284622848,
}
PREVIOUS_PREFLIGHT_FAILURE = {
    "run_id": 47507786691,
    "job_id": 145635919680,
    "artifact_id": 15926964914,
    "artifact_sha256": "31d538a9b0ef85b805c444f0a3ae7fd9d76f036d34a66c2749d8286e0ae6736a",
    "result": "preflight stopped before Native: py_compile created untracked tests/__pycache__ files; no B06 Native case ran",
}

ALLOWED_CHANGED_PATHS = {
    MANIFEST_REL,
    "tests/run_stage02_b06_public_five_field_v2.py",
    ".github/workflows/wat-stage02-b06-public-five-field-v2.yml",
    ".github/workflows/canonical-names-lock.yml",
    "artifacts/stage02-b06-public-five-field-v2-contract-20261205.md",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def write_json(path: pathlib.Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
                    encoding="utf-8")


def build_five_case_expected(out: pathlib.Path, manifest: dict) -> tuple[dict, dict]:
    expected, oracle_receipt = base.build_expected_bounded(out)
    labels = [case["label"] for case in expected["cases"]]
    require(labels == EXPECTED_LABELS[:4], "independent oracle four-case order changed")

    previous, current, following = expected["years"]
    require(previous["year"] == 4999 and current["year"] == 5000 and following["year"] == 5001,
            "independent oracle year identity changed")
    require(current["close_day"] == following["open_day"],
            "year-5000 close and year-5001 open are no longer the same boundary day")

    closing_plus_one = current["close_day"] + 1
    next_open_plus_one = following["open_day"] + 1
    require(closing_plus_one == next_open_plus_one,
            "historical closing+1 and next-open+1 are not the same civil day")
    require(closing_plus_one == HISTORICAL_FAILURE["target_day"],
            "historical closing+1 target drifted from the recorded OOB witness")

    next_case = next(case for case in expected["cases"] if case["label"] == "next-open+1")
    expected_fields = [str(following["first"][0]), *following["first"][1:]]
    require(next_case["target"] == next_open_plus_one and next_case["expected"] == expected_fields,
            "independent year-5001 first-day oracle changed")
    require(expected_fields == HISTORICAL_FAILURE["expected_fields"],
            "independent year-5001 fields no longer match the historical failure witness")

    # The fifth case is intentionally a separate fresh Native instance for the
    # same civil date as next-open+1; it is not represented as a fifth distinct date.
    expected["cases"].append({
        "label": "historical-closing+1-year5001",
        "target": closing_plus_one,
        "year": 5001,
        "target_offset_zero_based": 0,
        "expected": expected_fields,
        "same_civil_day_as": "next-open+1",
        "historical_failure_witness": True,
    })
    expected["scope"] = "FIVE_PUBLIC_FIELD_NATIVE_DIFFERENTIAL_WITH_EXPLICIT_HISTORICAL_FAILURE_ALIAS"
    expected["candidate_id"] = manifest["candidate_id"]
    expected["historical_failure_witness"] = {
        **HISTORICAL_FAILURE,
        "same_civil_day_as": "next-open+1",
        "independent_oracle_fields": expected_fields,
        "separate_fresh_native_instance": True,
    }
    expected["prior_full_weave_native_evidence"] = PRIOR_FULL_PASS
    require([case["label"] for case in expected["cases"]] == EXPECTED_LABELS,
            "five-case expected record identity changed")
    write_json(out / "boundary-expected.json", expected)
    return expected, oracle_receipt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence_dir")
    args = parser.parse_args()

    os.chdir(ROOT)
    out = pathlib.Path(args.evidence_dir).resolve()

    branch_name = git("branch", "--show-current")
    head_sha = git("rev-parse", "HEAD")
    parent_sha = git("rev-parse", "HEAD^")
    require(branch_name == BRANCH, "wrong branch")
    candidate_base_head = "d0ccd1cd18b72cb2289193b8b1e62c76f0f7b5f9"
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", candidate_base_head, head_sha],
        cwd=ROOT, check=True,
    )
    status_lines = git("status", "--porcelain", "--untracked-files=all").splitlines()
    dirty_lines = [
        line for line in status_lines
        if not line[3:].startswith("evidence/b06-public-five-field-v2/")
    ]
    require(not dirty_lines, "checkout has unexpected changes: " + repr(dirty_lines))
    out.mkdir(parents=True, exist_ok=True)
    if os.environ.get("GITHUB_REF_NAME"):
        require(os.environ["GITHUB_REF_NAME"] == BRANCH, "workflow branch mismatch")
    if os.environ.get("GITHUB_SHA"):
        require(os.environ["GITHUB_SHA"] == head_sha, "checkout HEAD differs from GITHUB_SHA")

    manifest_path = ROOT / MANIFEST_REL
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    manifest_git_blob = git("rev-parse", "HEAD:" + MANIFEST_REL)
    require(manifest_git_blob == MANIFEST_BLOB, "candidate manifest Git blob mismatch")
    require(manifest["created_from_head"] == candidate_base_head,
            "candidate base HEAD differs from the verified source HEAD")
    require(manifest["candidate_id"] == "OPTION_B_B06_PUBLIC_FIVE_FIELD_V2",
            "candidate ID mismatch")
    require(manifest["project_id"] == PROJECT and manifest["branch"] == BRANCH,
            "manifest project/branch mismatch")
    require(manifest["status"] == "QA_ONLY_CANDIDATE_NOT_ACCEPTED",
            "candidate status must remain QA-only and not accepted")
    require(manifest["layout_kind"] == "FULL_RELOCATION_GUARDED",
            "candidate layout kind mismatch")

    pinned = manifest["source_pins"]
    for entry in pinned.values():
        path = entry["path"]
        expected_blob = entry["git_blob"]
        actual_blob = git("rev-parse", "HEAD:" + path)
        parent_blob = git("rev-parse", "HEAD^:" + path)
        require(actual_blob == expected_blob, "pinned source blob mismatch: " + path)
        require(parent_blob == actual_blob, "pinned source changed in candidate commit: " + path)

    changed_paths = set(filter(None, git("diff", "--name-only", candidate_base_head, head_sha).splitlines()))
    require(changed_paths == ALLOWED_CHANGED_PATHS,
            "unexpected candidate commit path set: " + repr(sorted(changed_paths)))

    expected, oracle_receipt = build_five_case_expected(out, manifest)
    require([item["label"] for item in manifest["test_cases"]] == EXPECTED_LABELS,
            "manifest five-case list mismatch")
    require(oracle_receipt["address_space_limit_bytes"] <= 805306368,
            "independent oracle address-space cap exceeded")
    require(oracle_receipt["cpu_limit_seconds"] <= 90,
            "independent oracle CPU cap exceeded")
    require(oracle_receipt["wall_watchdog_seconds"] == 120,
            "independent oracle wall watchdog mismatch")

    # Rebuild the temporary Option B call chain from the exact pinned source.
    # No accepted B03 Native test is re-run, and no production file is written.
    base.callsite_qa.prepare(out)
    subprocess.run(
        [sys.executable, "tests/prepare_stage02_option_b_callsite.py", str(out)],
        cwd=ROOT, check=True, timeout=60,
    )
    generated_hashes = {
        "qa_alias_safe.wat": base.HISTORICAL_QA_ALIAS_SAFE_WAT_SHA256,
        "qa_callsite_tmp8_baseline.wat": base.HISTORICAL_QA_CALLSITE_TMP8_WAT_SHA256,
        "qa_callsite.wat": base.HISTORICAL_QA_CALLSITE_WAT_SHA256,
    }
    for filename, expected_hash in generated_hashes.items():
        actual_hash = base.sha256((out / filename).read_bytes())
        require(actual_hash == expected_hash, "pinned temporary callsite output drift: " + filename)

    audit = json.loads((out / "callsite-audit.json").read_text(encoding="utf-8"))
    require(audit.get("candidate_git_blob") == pinned["option_b_residue_wat"]["git_blob"],
            "temporary callsite audit candidate blob mismatch")
    require(audit.get("residue_implementation") == "OPTION_B_LOCAL_LIMBS_LEGACY_CELL_ADAPTER",
            "temporary callsite is not the pinned Option B local-limb adapter")

    source = (out / "qa_callsite.wat").read_text(encoding="utf-8")
    require("qa_log_reset" in source and "qa_log_count" in source and "qa_r_add_small" in source,
            "temporary callsite instrumentation missing")
    original_layout = base.assert_layout(source)
    instrumented = base.instrument_wat(source)

    relocations = manifest["relocations"]
    require({item["symbol"] for item in relocations} ==
            {"s_WF_OUT", "s_CT_SLOTS_A", "s_CT_SLOTS_B"},
            "candidate relocation symbol set changed")
    candidate_source = instrumented
    for item in relocations:
        symbol = item["symbol"]
        old_address = item["from"]
        new_address = item["to"]
        require(base.global_addr(candidate_source, symbol) == old_address,
                "candidate source address drift: " + symbol)
        candidate_source = base.set_global(candidate_source, symbol, old_address, new_address)

    for symbol, address in manifest["expected_addresses"].items():
        require(base.global_addr(candidate_source, symbol) == address,
                "candidate final address mismatch: " + symbol)

    capacity_bytes = manifest["limits"]["max_year_length"] * 4
    require(capacity_bytes == 23112, "candidate capacity byte count mismatch")
    for name, item in manifest["guard_zones"].items():
        start, sentinel = base.GUARDS[name]
        require(item["start"] == start and item["bytes"] == base.GUARD_BYTES
                and item["sentinel"] == sentinel, "guard contract drift: " + name)
    require(manifest["trace_reservation"]["base"] == base.TRACE_BASE,
            "trace reservation base mismatch")
    require(manifest["trace_reservation"]["end_exclusive"] == base.TRACE_BUFFER_END,
            "trace reservation end mismatch")
    require(manifest["trace_reservation"]["record_capacity"] == base.TRACE_RECORD_CAPACITY,
            "trace record capacity mismatch")

    candidate_wat = out / "candidate-v2.wat"
    candidate_wasm = out / "candidate-v2.wasm"
    candidate_wat.write_text(candidate_source, encoding="utf-8")
    compiled = base.compile_variant(candidate_wat, candidate_wasm, out)
    require(compiled["wasm_bytes"] > 0, "compiled candidate WASM is empty")
    require(compiled["wasm_sha256"] != base.HISTORICAL_QA_CALLSITE_WASM_SHA256,
            "fresh relocated candidate unexpectedly equals historical unrelocated WASM")

    layout_receipt = {
        "candidate_id": manifest["candidate_id"],
        "layout_kind": manifest["layout_kind"],
        "original_layout": original_layout,
        "final_addresses": {
            name: base.global_addr(candidate_source, name)
            for name in manifest["expected_addresses"]
        },
        "relocations": relocations,
        "guard_zones": manifest["guard_zones"],
        "trace_reservation": manifest["trace_reservation"],
        "production_source_modified": False,
        "stage02_accepted": False,
    }
    write_json(out / "candidate-layout-and-guards.json", layout_receipt)

    identity = {
        "project_id": PROJECT,
        "branch": BRANCH,
        "head_sha": head_sha,
        "parent_sha": parent_sha,
        "candidate_base_head": candidate_base_head,
        "run_id": os.environ.get("GITHUB_RUN_ID"),
        "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
        "candidate_id": manifest["candidate_id"],
        "candidate_manifest_path": MANIFEST_REL,
        "candidate_manifest_git_blob": manifest_git_blob,
        "candidate_manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "normative_wat_blob": pinned["normative_calendar_wide_wat"]["git_blob"],
        "option_b_blob": pinned["option_b_residue_wat"]["git_blob"],
        "oracle_blobs": {
            "boundary": pinned["b06_boundary_oracle"]["git_blob"],
            "weave": pinned["independent_weave_oracle"]["git_blob"],
        },
        "candidate_wat_sha256": compiled["wat_sha256"],
        "candidate_wasm_sha256": compiled["wasm_sha256"],
        "candidate_wasm_bytes": compiled["wasm_bytes"],
        "five_case_labels": EXPECTED_LABELS,
    }
    write_json(out / "identity-and-build.json", identity)

    # The existing bounded Native harness is reused unchanged. The candidate
    # manifest supplies the relocated addresses; each case gets a fresh WASM instance.
    native_receipt = base.run_node(
        "full",
        [str(candidate_wasm), str(out / "boundary-expected.json"), str(manifest_path)],
        out,
        "candidate-v2-full-native",
        timeout_seconds=manifest["limits"]["native_watchdog_seconds"],
        rss_limit_bytes=manifest["limits"]["native_rss_limit_bytes"],
    )
    native_lines = [
        line for line in (out / "candidate-v2-full-native.stdout.jsonl")
        .read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    require(len(native_lines) == 6,
            "Native output must contain five case records and one gate record")
    records = [json.loads(line) for line in native_lines]
    case_records, gate = records[:-1], records[-1]
    require([record.get("case") for record in case_records] == EXPECTED_LABELS,
            "Native case order/identity mismatch")
    for record in case_records:
        require(record.get("all_five_accessors_match") is True,
                "five public accessors mismatch: " + str(record.get("case")))
        require(record.get("full_weave_match") is True,
                "full independent weave mismatch: " + str(record.get("case")))
        require(record.get("guard_zones_intact") is True,
                "candidate guard zone corruption: " + str(record.get("case")))
        require(record.get("year_length_bound_5778") is True,
                "year-length bound failed: " + str(record.get("case")))
        require(record.get("expected_fields") == record.get("actual_fields"),
                "Native public fields differ: " + str(record.get("case")))
    by_label = {record["case"]: record for record in case_records}
    next_case = by_label["next-open+1"]
    historical_case = by_label["historical-closing+1-year5001"]
    require(historical_case["target"] == next_case["target"] == HISTORICAL_FAILURE["target_day"],
            "historical closing+1 alias target mismatch")
    require(historical_case["expected_fields"] == next_case["expected_fields"]
            == HISTORICAL_FAILURE["expected_fields"],
            "historical closing+1 alias fields mismatch")
    require(gate.get("gate") == "B06_BOUNDARY_FULL_WEAVE_AND_FIVE_FIELD_PASS",
            "Native five-field/full-weave gate did not pass")
    require(gate.get("candidate_id") == manifest["candidate_id"],
            "Native gate candidate identity mismatch")
    require(gate.get("layout_kind") == manifest["layout_kind"],
            "Native gate layout identity mismatch")
    require(gate.get("cases") == 5 and gate.get("unique_years") == 3,
            "Native gate case/year totals mismatch")
    require(gate.get("stage02_accepted") is False,
            "QA-only B06 evidence must not auto-accept Stage02")

    receipt = {
        "project_id": PROJECT,
        "branch": BRANCH,
        "head_sha": head_sha,
        "parent_sha": parent_sha,
        "candidate_id": manifest["candidate_id"],
        "candidate_manifest": {
            "path": MANIFEST_REL,
            "git_blob": manifest_git_blob,
            "sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        },
        "source_pins": pinned,
        "candidate_build": compiled,
        "candidate_layout": layout_receipt,
        "independent_oracle": oracle_receipt,
        "historical_failure_witness": expected["historical_failure_witness"],
        "prior_full_weave_native_evidence": PRIOR_FULL_PASS,
        "previous_preflight_failure": PREVIOUS_PREFLIGHT_FAILURE,
        "native_receipt": native_receipt,
        "native_gate": gate,
        "native_cases": case_records,
        "temporary_qa_only": True,
        "production_source_modified": False,
        "b03_native_reexecuted": False,
        "stage02_accepted": False,
        "stage03_opened": False,
        "main_merge_release": False,
    }
    write_json(out / "candidate-v2-receipt.json", receipt)

    summary = {
        "gate": gate["gate"],
        "candidate_id": manifest["candidate_id"],
        "cases": gate["cases"],
        "unique_years": gate["unique_years"],
        "historical_closing_plus_one_retested": True,
        "historical_closing_plus_one_is_same_civil_day_as_next_open_plus_one": True,
        "candidate_wasm_sha256": compiled["wasm_sha256"],
        "native_elapsed_seconds": native_receipt["elapsed_seconds"],
        "native_peak_sampled_rss_bytes": native_receipt["peak_sampled_rss_bytes"],
        "stage02_accepted": False,
        "stage03_opened": False,
    }
    write_json(out / "summary.json", summary)

    source_files = [entry["path"] for entry in pinned.values()] + [
        MANIFEST_REL,
        "tests/run_stage02_b06_public_five_field_v2.py",
        ".github/workflows/wat-stage02-b06-public-five-field-v2.yml",
        ".github/workflows/canonical-names-lock.yml",
        "artifacts/stage02-b06-public-five-field-v2-contract-20261205.md",
    ]
    sums = []
    for relative in sorted(set(source_files)):
        sums.append(hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
                    + "  source/" + relative)
    for path in sorted(out.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS.txt":
            sums.append(hashlib.sha256(path.read_bytes()).hexdigest()
                        + "  evidence/" + path.relative_to(out).as_posix())
    (out / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")

    print(json.dumps(summary, separators=(",", ":"), ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("B06_PUBLIC_FIVE_FIELD_V2_FAIL: " + str(exc), file=sys.stderr)
        raise
