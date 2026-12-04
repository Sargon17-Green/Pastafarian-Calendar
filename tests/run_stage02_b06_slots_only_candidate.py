#!/usr/bin/env python3
"""Run the versioned Option B B06 slots-only relocation candidate, QA-only."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))

import run_stage02_b06_boundary_qa as qa

PROJECT = "PC-BRANCH-WAT-SPANISH"
BRANCH = "WAT+Español"
CANDIDATE_REL = "candidates/option-b/b06_slots_only_layout_v1.json"
CANDIDATE_MANIFEST_BLOB = "d8fe1717ab51cf15fb254668c70b264d5318f1e7"
NODE_RUNNER_BLOB = "227d4f8829c3f0d3eb5e0af1541ebff58fd8fa89"
BASE_B06_RUNNER_BLOB = "d544991e0d82a8d72d4f9108510bb07dee507456"
CANDIDATE_BASE_HEAD = "f5c061b28c935eb731405690cb95ed20c9291ba6"
SOURCE_BLOB = "70267bb5730678f81d6138a2224d6b8d9a193eb8"
OPTION_B_BLOB = "acbbd15e24c2f7eec8f8cabe49df10292f9a880e"
BOUNDARY_ORACLE_BLOB = "429b0ff4799004c445e723c8131fcd4597989da8"
WEAVE_ORACLE_BLOB = "5793a3a9e310f6515d33fd86362324ba0f577a34"
BOOTSTRAP_BLOB = "a803abe599de3b8df4f9ad0afd1136c2442cb2aa"
WIDE_INTEGER_BLOB = "511e005f4cb47829aeb0d225d590774c64789027"
ADAPTER_BLOB = "807ed2ab0e529e5457fe7dad3e88da1e366fb129"
CALLSITE_QA_BLOB = "2a0df9cf48a6ab0e7203af141798c298f4fc5648"
GLOBAL_RE = re.compile(r"\(global \$([^ ]+) i32 \(i32\.const ([0-9]+)\)\)")

SLOT_GUARD_EXPORT = r"""
  (func (export "qa_slots_guards_ok") (result i32)
    (i32.and
      (call $qa_check_guard (i32.const 49039936) (i32.const 31003))
      (i32.and
        (call $qa_check_guard (i32.const 49063112) (i32.const 31004))
        (i32.and
          (call $qa_check_guard (i32.const 49063936) (i32.const 31005))
          (call $qa_check_guard (i32.const 49087112) (i32.const 31006))))))
"""


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def static_globals(source: str) -> dict[str, int]:
    return {name: int(value) for name, value in GLOBAL_RE.findall(source)}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def validate_manifest(manifest: dict) -> None:
    require(manifest.get("candidate_id") == "OPTION_B_B06_SLOTS_ONLY_V1", "candidate ID mismatch")
    require(manifest.get("project_id") == PROJECT, "candidate project ID mismatch")
    require(manifest.get("branch") == BRANCH, "candidate branch mismatch")
    require(manifest.get("version") == 1, "candidate version mismatch")
    require(manifest.get("status") == "QA_ONLY_CANDIDATE_NOT_ACCEPTED", "candidate status mismatch")
    require(manifest.get("layout_kind") == "SLOTS_ONLY_RELOCATION", "candidate layout kind mismatch")
    require(manifest.get("created_from_head") == CANDIDATE_BASE_HEAD, "candidate base HEAD provenance mismatch")
    require(manifest.get("relocations") == [
        {"symbol": "s_CT_SLOTS_A", "from": 1000000, "to": 49040000, "element": "i32",
         "element_bytes": 4, "capacity_elements": 5778, "capacity_bytes": 23112},
        {"symbol": "s_CT_SLOTS_B", "from": 1020000, "to": 49064000, "element": "i32",
         "element_bytes": 4, "capacity_elements": 5778, "capacity_bytes": 23112},
    ], "candidate relocation contract drift")
    require(manifest.get("expected_addresses") == {
        "s_WF_OUT": 213000,
        "s_WF_COUNTS": 233000,
        "s_WF_FIRSTPOS": 234000,
        "s_WF_LASTPOS": 235000,
        "s_CT_SLOTS_A": 49040000,
        "s_CT_SLOTS_B": 49064000,
        "s_CT_Q": 1040000,
        "s_CT_PREFIX_BASE": 1100000,
    }, "candidate expected-address map drift")
    require(manifest.get("guarded_buffers") == ["s_CT_SLOTS_A", "s_CT_SLOTS_B"],
            "candidate guard contract drift")
    require(manifest.get("guard_zones") == [
        {"name": "slots_a_before", "start": 49039936, "bytes": 64, "sentinel": 31003},
        {"name": "slots_a_after", "start": 49063112, "bytes": 64, "sentinel": 31004},
        {"name": "slots_b_before", "start": 49063936, "bytes": 64, "sentinel": 31005},
        {"name": "slots_b_after", "start": 49087112, "bytes": 64, "sentinel": 31006},
    ], "candidate guard-zone addresses drift")
    require(manifest.get("directional_seals") == {"forward": 11, "backward": 12, "inverse": False},
            "directional seal policy drift")
    require(manifest.get("test_cases") == [
        {"label": "previous-close", "year": 4999},
        {"label": "current-open+1", "year": 5000},
        {"label": "current-close", "year": 5000},
        {"label": "next-open+1", "year": 5001},
    ], "candidate four-boundary matrix drift")
    limits = manifest.get("limits", {})
    require(limits.get("max_year_length") == 5778, "year-length bound drift")
    require(limits.get("native_watchdog_seconds") == 180, "Native watchdog drift")
    require(limits.get("native_rss_limit_bytes") == 1024 ** 3, "Native RSS limit drift")
    require(limits.get("node_heap_limit_mib") == 256, "Node heap limit drift")
    require(limits.get("compile_timeout_seconds") == 60, "compile timeout drift")
    require(limits.get("validate_timeout_seconds") == 30, "validation timeout drift")
    require(limits.get("oracle_address_space_limit_bytes") == 768 * 1024 * 1024,
            "oracle address-space limit drift")
    require(limits.get("oracle_cpu_limit_seconds") == 90, "oracle CPU limit drift")
    require(limits.get("oracle_wall_watchdog_seconds") == 120, "oracle watchdog drift")


def add_slot_guard_export(source: str) -> str:
    if "qa_slots_guards_ok" in source:
        raise RuntimeError("duplicate slot-guard export")
    source = source.rstrip()
    if not source.endswith(")"):
        raise RuntimeError("unexpected instrumented WAT module terminator")
    return source[:-1] + "\n" + SLOT_GUARD_EXPORT + "\n)\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence_dir")
    args = parser.parse_args()

    os.chdir(ROOT)
    out = pathlib.Path(args.evidence_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)

    candidate_path = ROOT / CANDIDATE_REL
    manifest_bytes = candidate_path.read_bytes()
    manifest = json.loads(manifest_bytes.decode("utf-8"))
    validate_manifest(manifest)

    head_sha = git("rev-parse", "HEAD")
    branch_name = git("branch", "--show-current")
    require(branch_name == BRANCH, "wrong checked-out branch: " + branch_name)
    if os.environ.get("GITHUB_REF_NAME"):
        require(os.environ["GITHUB_REF_NAME"] == BRANCH, "workflow branch mismatch")
    if os.environ.get("GITHUB_SHA"):
        require(os.environ["GITHUB_SHA"] == head_sha, "checkout HEAD differs from GITHUB_SHA")

    pinned_blobs = {
        CANDIDATE_REL: CANDIDATE_MANIFEST_BLOB,
        "tests/stage02_b06_boundary_qa.mjs": NODE_RUNNER_BLOB,
        "tests/run_stage02_b06_boundary_qa.py": BASE_B06_RUNNER_BLOB,
        "oracle/normative_calendar_wide.wat": SOURCE_BLOB,
        "candidates/option-b/alias_safe_residue.wat": OPTION_B_BLOB,
        "tests/stage02_b06_boundary_oracle.py": BOUNDARY_ORACLE_BLOB,
        "tests/stage02_calendar_weave_independent_oracle.py": WEAVE_ORACLE_BLOB,
        "src/monster_bootstrap.wat": BOOTSTRAP_BLOB,
        "src/wide_integer.wat": WIDE_INTEGER_BLOB,
        "tests/prepare_stage02_option_b_callsite.py": ADAPTER_BLOB,
        "tests/run_stage02_b03_callsite_qa.py": CALLSITE_QA_BLOB,
    }
    for path, expected_blob in pinned_blobs.items():
        actual_blob = git("rev-parse", "HEAD:" + path)
        require(actual_blob == expected_blob, "pinned blob mismatch for {}: {}".format(path, actual_blob))

    limits = manifest["limits"]
    expected, oracle_receipt = qa.build_expected_bounded(out)
    labels = [case["label"] for case in expected["cases"]]
    require(labels == [item["label"] for item in manifest["test_cases"]], "independent oracle case order mismatch")
    require(expected["max_year_length"] == limits["max_year_length"], "independent oracle year bound mismatch")
    require(max(year["length"] for year in expected["years"]) <= limits["max_year_length"],
            "independent oracle produced a year above the normative bound")

    # Generate the same temporary Option B callsite module used by the accepted B03/B06 QA path.
    qa.callsite_qa.prepare(out)
    subprocess.run(
        [sys.executable, "tests/prepare_stage02_option_b_callsite.py", str(out)],
        cwd=ROOT, check=True, timeout=60,
    )
    base_wat_path = out / "qa_callsite.wat"
    base_source = base_wat_path.read_text(encoding="utf-8")
    audit = json.loads((out / "callsite-audit.json").read_text(encoding="utf-8"))
    require(audit.get("candidate_git_blob") == OPTION_B_BLOB, "generated module does not use pinned Option B candidate")
    require(audit.get("residue_implementation") == "OPTION_B_LOCAL_LIMBS_LEGACY_CELL_ADAPTER",
            "generated module Option B adapter identity mismatch")
    qa.assert_layout(base_source)

    instrumented = add_slot_guard_export(qa.instrument_wat(base_source))
    before_globals = static_globals(instrumented)
    candidate_source = instrumented
    for relocation in manifest["relocations"]:
        candidate_source = qa.set_global(
            candidate_source, relocation["symbol"], relocation["from"], relocation["to"]
        )

    after_globals = static_globals(candidate_source)
    expected_globals = dict(before_globals)
    for relocation in manifest["relocations"]:
        require(before_globals.get(relocation["symbol"]) == relocation["from"],
                "candidate relocation source address mismatch for " + relocation["symbol"])
        expected_globals[relocation["symbol"]] = relocation["to"]
    require(after_globals == expected_globals, "candidate changes globals beyond the two slots-only relocations")
    for symbol, address in manifest["expected_addresses"].items():
        require(after_globals.get(symbol) == address, "candidate address mismatch for " + symbol)

    slot_a = manifest["expected_addresses"]["s_CT_SLOTS_A"]
    slot_b = manifest["expected_addresses"]["s_CT_SLOTS_B"]
    capacity_bytes = limits["max_year_length"] * 4
    guard_bytes = 64
    require(slot_a % 64 == 0 and slot_b % 64 == 0, "relocated slot arrays are not 64-byte aligned")
    require(slot_a + capacity_bytes + guard_bytes <= slot_b - guard_bytes,
            "slot A capacity/guards overlap slot B pre-guard")
    require(slot_b + capacity_bytes + guard_bytes < 49600000,
            "slot B capacity/guards overlap the QA trace reservation")
    permitted = {"s_CT_SLOTS_A", "s_CT_SLOTS_B"}
    for name, address in after_globals.items():
        if slot_a - guard_bytes <= address < slot_b + capacity_bytes + guard_bytes:
            require(name in permitted, "unaccounted static global in relocated slot band: " + name)

    candidate_wat = out / "option_b_b06_slots_only_candidate.wat"
    candidate_wasm = out / "option_b_b06_slots_only_candidate.wasm"
    candidate_wat.write_text(candidate_source, encoding="utf-8")
    compiled = qa.compile_variant(candidate_wat, candidate_wasm, out)

    shutil_copy = out / "candidate-layout.json"
    shutil_copy.write_bytes(manifest_bytes)
    identity = [
        "PROJECT_ID=" + PROJECT,
        "BRANCH=" + BRANCH,
        "HEAD_SHA=" + head_sha,
        "CANDIDATE_BASE_HEAD=" + CANDIDATE_BASE_HEAD,
        "CANDIDATE_ID=" + manifest["candidate_id"],
        "CANDIDATE_MANIFEST_GIT_BLOB=" + CANDIDATE_MANIFEST_BLOB,
        "CANDIDATE_WAT_SHA256=" + compiled["wat_sha256"],
        "CANDIDATE_WASM_SHA256=" + compiled["wasm_sha256"],
    ]
    (out / "identity.txt").write_text("\n".join(identity) + "\n", encoding="utf-8")

    native_receipt = qa.run_node(
        "full",
        [str(candidate_wasm), str(out / "boundary-expected.json"), str(candidate_path)],
        out,
        "candidate-full-native",
        timeout_seconds=limits["native_watchdog_seconds"],
        rss_limit_bytes=limits["native_rss_limit_bytes"],
    )
    stdout_path = out / "candidate-full-native.stdout.jsonl"
    records = [json.loads(line) for line in stdout_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    case_records = [record for record in records if "case" in record]
    summaries = [record for record in records if "gate" in record]
    require(len(case_records) == 4 and len(summaries) == 1, "Native output did not contain four cases and one summary")
    summary = summaries[0]
    require([record["case"] for record in case_records] == labels, "Native boundary case order mismatch")
    require(summary.get("gate") == "B06_BOUNDARY_FULL_WEAVE_AND_FIVE_FIELD_PASS", "Native full-weave gate missing")
    require(summary.get("candidate_id") == manifest["candidate_id"], "Native candidate identity mismatch")
    require(summary.get("layout_kind") == "SLOTS_ONLY_RELOCATION", "Native candidate layout identity mismatch")
    require(summary.get("cases") == 4 and summary.get("unique_years") == 3, "Native boundary cardinality mismatch")
    require(summary.get("max_year_length") == 5778, "Native maximum year bound mismatch")
    require(summary.get("stage02_accepted") is False, "B06 candidate must not accept Stage02")
    for record, case in zip(case_records, expected["cases"]):
        require(record.get("all_five_accessors_match") is True, "five-field mismatch for " + case["label"])
        require(record.get("full_weave_match") is True, "full-weave mismatch for " + case["label"])
        require(record.get("guard_zones_intact") is True, "slot guard corruption for " + case["label"])
        require(record.get("year_length_bound_5778") is True, "year-length bound missing for " + case["label"])
        require(record.get("actual_fields") == [str(case["expected"][0]), *case["expected"][1:]],
                "Native actual fields differ from independent oracle for " + case["label"])
    next_case = next(record for record in case_records if record["case"] == "next-open+1")
    next_year = next(year for year in expected["years"] if year["year"] == 5001)
    expected_output_overlap = max(0, next_year["length"] * 4 -
                                  (manifest["expected_addresses"]["s_WF_COUNTS"] -
                                   manifest["expected_addresses"]["s_WF_OUT"]))
    require(expected_output_overlap > 0, "next-open+1 did not exercise the preserved output/scratch boundary")
    require(next_case.get("output_scratch_overlap_bytes") == expected_output_overlap,
            "observed output/scratch overlap differs from independent length calculation")
    require(summary.get("full_weave_bytes_compared") ==
            sum(record["full_weave_positions"] * 4 for record in case_records),
            "full-weave byte total mismatch")

    receipt = {
        "project_id": PROJECT,
        "branch": BRANCH,
        "head_sha": head_sha,
        "candidate_base_head": CANDIDATE_BASE_HEAD,
        "candidate_id": manifest["candidate_id"],
        "candidate_manifest_git_blob": CANDIDATE_MANIFEST_BLOB,
        "candidate_manifest_sha256": sha256(manifest_bytes),
        "candidate_layout_kind": manifest["layout_kind"],
        "source_pins": manifest["source_pins"],
        "candidate_wat_sha256": compiled["wat_sha256"],
        "candidate_wasm_sha256": compiled["wasm_sha256"],
        "candidate_wasm_bytes": compiled["wasm_bytes"],
        "native": native_receipt,
        "oracle": oracle_receipt,
        "case_results": case_records,
        "summary": summary,
        "source_mutations": {
            "bootstrap_changed": False,
            "wide_integer_changed": False,
            "normative_oracle_changed": False,
            "production_integration": False,
        },
        "stage02_accepted": False,
        "stage03_opened": False,
        "main_merge_release": False,
    }
    (out / "candidate-receipt.json").write_text(
        json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    summary_output = {
        "project_id": PROJECT,
        "branch": BRANCH,
        "head_sha": head_sha,
        "candidate_id": manifest["candidate_id"],
        "candidate_wat_sha256": compiled["wat_sha256"],
        "candidate_wasm_sha256": compiled["wasm_sha256"],
        "native_exit_code": native_receipt["exit_code"],
        "native_elapsed_seconds": native_receipt["elapsed_seconds"],
        "native_peak_sampled_rss_bytes": native_receipt["peak_sampled_rss_bytes"],
        "cases": [record["case"] for record in case_records],
        "full_weave_bytes_compared": summary["full_weave_bytes_compared"],
        "stage02_accepted": False,
    }
    # Materialize the summary before hashing the evidence directory; do not tee into a file concurrently.
    (out / "summary.json").write_text(
        json.dumps(summary_output, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    source_paths = [
        CANDIDATE_REL,
        "tests/run_stage02_b06_slots_only_candidate.py",
        "tests/stage02_b06_boundary_qa.mjs",
        "tests/run_stage02_b06_boundary_qa.py",
        "tests/prepare_stage02_option_b_callsite.py",
        "tests/run_stage02_b03_callsite_qa.py",
        "tests/stage02_b06_boundary_oracle.py",
        "tests/stage02_calendar_weave_independent_oracle.py",
        "candidates/option-b/alias_safe_residue.wat",
        "oracle/normative_calendar_wide.wat",
        "src/monster_bootstrap.wat",
        "src/wide_integer.wat",
    ]
    sums = []
    for relative in source_paths:
        sums.append("{}  source/{}".format(sha256((ROOT / relative).read_bytes()), relative))
    for path in sorted(out.iterdir()):
        if path.is_file() and path.name != "SHA256SUMS.txt":
            sums.append("{}  evidence/{}".format(sha256(path.read_bytes()), path.name))
    (out / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")

    print(json.dumps(summary_output, ensure_ascii=False))


if __name__ == "__main__":
    main()
