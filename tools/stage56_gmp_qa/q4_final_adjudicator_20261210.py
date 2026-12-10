#!/usr/bin/env python3
"""Pengesah akhir Q4; kekalkan ketidakpadanan koordinat mentah sejarah."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import sys

PRODUCTION_HEAD = "fcaf1674d2c4125b6794fd37312f68d11aa2a8dd"
CANONICAL_SOURCE = "cc2cf0b422757a5e7c33218ce30cffa8f99c6786"
INPUT_SHA256 = "ea0482d2c9777766f06e4fbf6c28d4de145cb1fa0e2ae9b822e2601fd314cb6e"
EXPECTED_SHA256 = "6439606714aa67975b1c923dda1f3fd75739dfbc4ba6a4151924a201a198dc47"
STRUCTURE_SHA256 = "285a33347003387843b93aaa52f436275cd627120566020abcb25ded8a377da7"
CANDIDATE_BLOB = "db1b4d56a01c741ea27e03fca04e833d7d41800a"
OVERLAY_BEFORE = {
    "src/BigInt.php": "3ec9a816ed2c704998018abab36efa5a8e98d20c",
    "src/Patches/MonthWeavingInterleaving56.php": "05a348188f1752c8f10699ea7b76ecd24ad44238",
}
OVERLAY_AFTER = {
    "src/BigInt.php": "049bdf73242b24a51357da1ab832df6c92c69d83",
    "src/Patches/MonthWeavingInterleaving56.php": "a522a7b18a48a711da4b1803aa75da86802255c0",
}


def sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def verify_manifest(root):
    root = Path(root)
    manifest = root / "SHA256SUMS"
    if not manifest.is_file():
        raise ValueError("MANIFEST_MISSING_" + str(root))
    listed = set()
    for line in manifest.read_text(encoding="utf-8").splitlines():
        parts = line.split("  ", 1)
        if len(parts) != 2:
            raise ValueError("MANIFEST_FORMAT")
        digest, name = parts
        name = name.removeprefix("./")
        rel = PurePosixPath(name)
        if rel.is_absolute() or ".." in rel.parts or "\\" in name or name in listed:
            raise ValueError("MANIFEST_PATH_OR_DUPLICATE")
        path = root.joinpath(*rel.parts)
        if not path.is_file() or sha_file(path) != digest:
            raise ValueError("MANIFEST_HASH_" + name)
        listed.add(name)
    actual = {
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and p != manifest
    }
    if listed != actual or not listed:
        raise ValueError("MANIFEST_COVERAGE")
    return len(listed)


def need(ok, code, failures):
    if not ok:
        failures.append(code)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight-dir", required=True, type=Path)
    parser.add_argument("--oracle-dir", required=True, type=Path)
    parser.add_argument("--native-dir", required=True, type=Path)
    parser.add_argument("--comparison-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--expected-qa-head", default=os.environ.get("GITHUB_SHA", ""))
    parser.add_argument("--evidence-run-id", default=os.environ.get("GITHUB_RUN_ID"))
    parser.add_argument("--evidence-run-attempt", default=os.environ.get("GITHUB_RUN_ATTEMPT"))
    parser.add_argument("--adjudication-run-id", default=os.environ.get("GITHUB_RUN_ID"))
    args = parser.parse_args()

    preflight_dir = args.preflight_dir.resolve()
    oracle_dir = args.oracle_dir.resolve()
    native_dir = args.native_dir.resolve()
    comparison_dir = args.comparison_dir.resolve()
    output = args.output_dir.resolve()
    if output.exists():
        raise RuntimeError("OUTPUT_EXISTS")
    output.mkdir(parents=True)
    failures = []
    details = {}
    coordinate_gate_pass = False
    native_invocations = 0
    needs = json.loads(os.environ.get("NEEDS_JSON", "{}"))
    expected_qa = args.expected_qa_head
    run_id = args.evidence_run_id
    run_attempt = args.evidence_run_attempt
    adjudication_run_id = args.adjudication_run_id

    need(run_attempt == "1", "Q4_RUN_ATTEMPT_MUST_BE_ONE", failures)
    for job in ("verify", "q4_full_preflight", "q4_full_native", "q4_full_independent_comparison"):
        need((needs.get(job) or {}).get("result") == "success",
             "JOB_NOT_SUCCESS_" + job, failures)

    try:
        preflight_count = verify_manifest(preflight_dir)
        oracle_count = verify_manifest(oracle_dir)
        details["preflight_manifest_files"] = preflight_count
        details["oracle_manifest_files"] = oracle_count
        preflight = read_json(preflight_dir / "q4-preflight.json")
        preflight_meta = read_json(preflight_dir / "metadata.json")
        oracle_meta = read_json(oracle_dir / "metadata.json")
        expected = oracle_dir / "expected.json"
        structure_expected = oracle_dir / "q2-structure.json"
        need(preflight.get("status") == "Q4_PREPARED_NOT_DISPATCHED",
             "PRIOR_PREFLIGHT_STATUS", failures)
        need(preflight.get("production_head") == PRODUCTION_HEAD and
             preflight_meta.get("production_head") == PRODUCTION_HEAD and
             oracle_meta.get("production_head") == PRODUCTION_HEAD,
             "PRODUCTION_PIN", failures)
        need(preflight_meta.get("qa_head") == expected_qa and
             oracle_meta.get("qa_head") == expected_qa,
             "QA_PIN", failures)
        need(preflight_meta.get("q4_native_authorized_by_owner") is True,
             "OWNER_AUTHORIZATION", failures)
        need(preflight.get("q1", {}).get("status") == "PASS" and
             preflight.get("q2", {}).get("status") == "LIMITED_PASS_NOT_ACCEPTANCE" and
             preflight.get("q3", {}).get("status") == "NEGATIVE_RECOVERY_PASS_NOT_ACCEPTANCE",
             "PRIOR_Q1_Q3_GATES", failures)
        raw = preflight.get("external_raw_differential", {})
        need(raw.get("status") == "MISMATCH" and
             raw.get("raw_mismatch_still_fails") is True and
             raw.get("years") == [4999, 5000, 5001] and
             preflight_meta.get("raw_parity") is False,
             "HISTORICAL_RAW_MISMATCH_NOT_PRESERVED", failures)
        need(preflight.get("stage56_accepted") is False and
             preflight.get("production_mutated") is False and
             preflight.get("canonical_stage56_jobs_have_needs") is False and
             len(preflight.get("canonical_stage56_jobs", [])) == 11 and
             preflight.get("q1_manifest_files") == 19 and
             preflight.get("q2_manifest_files") == 47 and
             preflight.get("q3_manifest_files") == 25 and
             preflight.get("external_manifest_files") == 80 and
             preflight.get("external_semantic_differential", {}).get("status") ==
                 "EXTERNAL_SEMANTIC_DIFFERENTIAL_PASS_NOT_PHP_B5",
             "ORIGINAL_GATE_INVENTORY_OR_MANIFESTS", failures)
        need(sha_file(expected) == EXPECTED_SHA256 and
             oracle_meta.get("expected_sha256") == EXPECTED_SHA256,
             "EXPECTED_FREEZE_SHA", failures)
        need(sha_file(structure_expected) == STRUCTURE_SHA256 and
             oracle_meta.get("structure_sha256") == STRUCTURE_SHA256,
             "STRUCTURE_FREEZE_SHA", failures)
        details["preflight"] = {
            "status": preflight.get("status"),
            "q1": preflight.get("q1"),
            "q2": preflight.get("q2"),
            "q3": preflight.get("q3"),
            "external_raw_differential": raw,
            "canonical_stage56_jobs": len(preflight.get("canonical_stage56_jobs", [])),
            "stage56_accepted": False,
        }
    except Exception as exc:
        failures.append("PREFLIGHT_OR_ORACLE_" + type(exc).__name__ + "_" + str(exc))

    try:
        native_candidate = native_dir / "candidate"
        native_count = verify_manifest(native_candidate)
        details["native_manifest_files"] = native_count
        provenance = read_json(native_candidate / "provenance.json")
        actual = read_json(native_candidate / "actual.json")
        native_invocations = int("process_exit" in provenance)
        runtime = (native_dir / "php-runtime.txt").read_text(encoding="utf-8").strip()
        wrapper_exit = (native_dir / "wrapper.exit.txt").read_text(encoding="utf-8").strip()
        wrapper_stderr = (native_dir / "wrapper.stderr.txt").read_bytes()
        benign_git_progress = b"Preparing worktree (detached HEAD fcaf167)\n"
        wrapper_stderr_classification = (
            "EMPTY" if not wrapper_stderr else
            "EXPECTED_GIT_WORKTREE_PROGRESS" if wrapper_stderr == benign_git_progress else
            "UNEXPECTED"
        )
        need(wrapper_exit == "0" and
             wrapper_stderr_classification in ("EMPTY", "EXPECTED_GIT_WORKTREE_PROGRESS"),
             "NATIVE_WRAPPER_EXIT_OR_STDERR", failures)
        need(runtime == "8.3.37|8|0", "PHP_RUNTIME_NOT_PINNED_NO_GMP", failures)
        need(provenance.get("actual_sha256") == sha_file(native_candidate / "actual.json"),
             "NATIVE_ACTUAL_SHA", failures)
        need(provenance.get("runner_exit") == 0 and provenance.get("process_exit") == 0 and
             provenance.get("cleanup") is True and provenance.get("overlay_reverse_exact") is True,
             "NATIVE_RUNNER_OR_CLEANUP", failures)
        need(provenance.get("qa_head") == expected_qa and
             provenance.get("production_head") == PRODUCTION_HEAD and
             provenance.get("candidate_blob") == CANDIDATE_BLOB and
             provenance.get("input_sha256") == INPUT_SHA256,
             "NATIVE_SOURCE_IDENTITY", failures)
        need(provenance.get("overlay_before") == OVERLAY_BEFORE and
             provenance.get("overlay_after") == OVERLAY_AFTER,
             "NATIVE_OVERLAY_PINS", failures)
        resource = provenance.get("resource", {})
        need(resource.get("address_space_bytes") == 536870912 and
             0 <= resource.get("cpu_s", -1) <= 900 and
             0 <= resource.get("wall_s", -1) <= 900 and
             0 < resource.get("rss_kib", 0) <= 524288 and
             resource.get("enomem") == 0,
             "NATIVE_RESOURCE_LIMITS", failures)
        need((native_candidate / "stderr.txt").stat().st_size == 0 and
             (native_candidate / "exit.txt").read_text(encoding="utf-8").strip() == "0",
             "NATIVE_PROCESS_RECEIPT", failures)
        need(actual.get("status") == "Q2_CANDIDATE_ONLY_NOT_ACCEPTANCE" and
             actual.get("builds") == {"4999": 1, "5000": 1, "5001": 1} and
             len(actual.get("records", [])) == 9 and
             len(actual.get("internal_seams", [])) == 19 and
             0 < actual.get("peak_php_bytes", 0) <= 536870912,
             "NATIVE_COVERAGE", failures)
        details["native"] = {
            "invocations": 1,
            "status": provenance.get("status"),
            "actual_sha256": provenance.get("actual_sha256"),
            "resource": resource,
            "records": len(actual.get("records", [])),
            "internal_seams": len(actual.get("internal_seams", [])),
            "overlay_reverse_exact": provenance.get("overlay_reverse_exact"),
            "cleanup": provenance.get("cleanup"),
            "wrapper_stderr_classification": wrapper_stderr_classification,
        }
    except Exception as exc:
        failures.append("NATIVE_EVIDENCE_" + type(exc).__name__ + "_" + str(exc))

    try:
        comparison_count = verify_manifest(comparison_dir)
        details["comparison_manifest_files"] = comparison_count
        comparison = read_json(comparison_dir / "comparison.json")
        structure = read_json(comparison_dir / "structure.json")
        coordinate = read_json(comparison_dir / "coordinate-parity.json")
        native_actual_sha = sha_file(native_dir / "candidate" / "actual.json")
        need(comparison.get("actual_sha256") == native_actual_sha and
             comparison.get("expected_sha256") == EXPECTED_SHA256 and
             comparison.get("status") == "Q2_NINE_TARGETS_COMPARISON_ONLY" and
             comparison.get("target_count") == 9 and
             comparison.get("component_count") == 45 and
             comparison.get("year_seams") == 2,
             "INDEPENDENT_45_COMPONENT_ORACLE", failures)
        need(structure.get("actual_sha256") == native_actual_sha and
             structure.get("expected_sha256") == EXPECTED_SHA256 and
             structure.get("status") == "Q2_STRUCTURE_PYTHON_ONLY" and
             structure.get("source_commit") == CANONICAL_SOURCE and
             structure.get("internal_seam_count") == 19 and
             structure.get("internal_seam_target_count") == 38 and
             structure.get("internal_seam_component_count") == 190,
             "INDEPENDENT_INTERNAL_SEAM_ORACLE", failures)
        coordinate_gate_pass = (coordinate.get("php_sha") == PRODUCTION_HEAD and
             coordinate.get("canonical_sha") == CANONICAL_SOURCE and
             coordinate.get("source_bound_coordinate_parity") is True and
             coordinate.get("raw_parity") is False and
             coordinate.get("stage56_accepted") is False and
             0 <= coordinate.get("wall_seconds", 999999) <= 900 and
             0 <= coordinate.get("child_cpu_seconds", 999999) <= 900 and
             len(coordinate.get("rows", [])) == 9 and
             all(row.get("pass_") is True for row in coordinate.get("rows", [])))
        need(coordinate_gate_pass, "SOURCE_BOUND_COORDINATE_PARITY", failures)
        for name in ("comparison", "structure", "coordinate"):
            exit_file = comparison_dir / (name + ".exit.txt")
            stderr_file = comparison_dir / (name + ".stderr.txt")
            need(exit_file.is_file() and exit_file.read_text(encoding="utf-8").strip() == "0",
                 "INDEPENDENT_EXIT_" + name, failures)
            need(stderr_file.is_file() and stderr_file.stat().st_size == 0,
                 "INDEPENDENT_STDERR_" + name, failures)
        details["independent"] = {
            "comparison": {
                "targets": comparison.get("target_count"),
                "components": comparison.get("component_count"),
                "year_seams": comparison.get("year_seams"),
                "status": comparison.get("status"),
            },
            "structure": {
                "internal_seams": structure.get("internal_seam_count"),
                "targets": structure.get("internal_seam_target_count"),
                "components": structure.get("internal_seam_component_count"),
                "status": structure.get("status"),
            },
            "source_bound_coordinate_parity": {
                "pass": coordinate.get("source_bound_coordinate_parity"),
                "rows": len(coordinate.get("rows", [])),
                "raw_parity": coordinate.get("raw_parity"),
            },
        }
    except Exception as exc:
        failures.append("INDEPENDENT_EVIDENCE_" + type(exc).__name__ + "_" + str(exc))

    passed = not failures
    report = {
        "project_id": "PC-BRANCH-PHP-MALAY",
        "status": "Q4_FULL_NATIVE_PASS_NOT_STAGE56_ACCEPTANCE" if passed else "Q4_FULL_NATIVE_NOT_ACCEPTED",
        "owner_authorization": "OWNER_APPROVED_A_2026-12-10",
        "workflow_run_id": run_id,
        "workflow_run_attempt": run_attempt,
        "adjudication_workflow_run_id": adjudication_run_id,
        "qa_head": expected_qa,
        "production_head": PRODUCTION_HEAD,
        "canonical_source": CANONICAL_SOURCE,
        "q4_native_invocations": native_invocations,
        "q4_native_positive_processes": native_invocations,
        "raw_parity": False,
        "historical_raw_coordinate_mismatch": "PRESERVED_NOT_RECLASSIFIED",
        "source_bound_coordinate_parity": coordinate_gate_pass,
        "stage56_accepted": False,
        "production_mutated": False,
        "main_modified": False,
        "merged": False,
        "released": False,
        "production_promoted": False,
        "failures": failures,
        "details": details,
    }
    (output / "q4-adjudication.json").write_text(
        json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    (output / "SHA256SUMS").write_text(
        sha_file(output / "q4-adjudication.json") + "  q4-adjudication.json\n",
        encoding="utf-8",
    )
    print(report["status"])
    return 0 if passed else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, AssertionError, RuntimeError) as exc:
        print("Q4_ADJUDICATION_FATAL", repr(exc), file=sys.stderr)
        sys.exit(1)
