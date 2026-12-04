#!/usr/bin/env python3
"""Run the QA-only Option B B07 failure matrix with bounded resources."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import resource
import signal
import subprocess
import time


ROOT = pathlib.Path(__file__).resolve().parents[1]
PROJECT = "PC-BRANCH-WAT-SPANISH"
BRANCH = "WAT+Español"
MANIFEST_REL = "candidates/option-b/b07_failure_matrix_v1.json"
MANIFEST_BLOB = "6072160d24ca805326d4cd1f7d9cd0a1dc49a37b"
PROBE_REL = "tests/stage02_b07_failure_probe.wat"
PROBE_BLOB = "9e746544f8aa5b5f6f31272911d8ddb76189200b"
NODE_REL = "tests/stage02_b07_failure_matrix.mjs"
NODE_BLOB = "710c586f385df56739000f268e663f210f7119fb"
CONTRACT_REL = "artifacts/stage02-b07-failure-matrix-contract-20261204.md"
CONTRACT_BLOB = "4282546062e078c631864110b9f229914c6ad10a"
B06_MANIFEST_REL = "candidates/option-b/b06_slots_only_layout_v1.json"
B06_MANIFEST_BLOB = "d8fe1717ab51cf15fb254668c70b264d5318f1e7"
SOURCE_PINS = {
    "oracle/normative_calendar_wide.wat": "70267bb5730678f81d6138a2224d6b8d9a193eb8",
    "src/monster_bootstrap.wat": "a803abe599de3b8df4f9ad0afd1136c2442cb2aa",
    "src/wide_integer.wat": "511e005f4cb47829aeb0d225d590774c64789027",
    "candidates/option-b/alias_safe_residue.wat": "acbbd15e24c2f7eec8f8cabe49df10292f9a880e",
    "tests/stage02_b06_boundary_oracle.py": "429b0ff4799004c445e723c8131fcd4597989da8",
    "tests/stage02_calendar_weave_independent_oracle.py": "5793a3a9e310f6515d33fd86362324ba0f577a34",
}
EXPECTED_CASES = [
    "invalid-length-zero",
    "invalid-length-negative",
    "invalid-length-fractional",
    "invalid-length-nan",
    "invalid-length-infinity",
    "pointer-span-out-of-memory",
    "pointer-load-out-of-memory",
    "resource-exhaustion-memory-grow",
    "explicit-unreachable-trap",
    "infinite-loop-timeout",
]
EXPECTED_CLASSES = [
    "INVALID_LENGTH",
    "POINTER_OUT_OF_MEMORY",
    "RESOURCE_EXHAUSTED",
    "TRAP",
    "TIMEOUT",
]


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def apply_limits() -> None:
    # WABT is small and receives both CPU and virtual-address-space limits.
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    limit = 1024 * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))


def apply_node_cpu_limit() -> None:
    # V8 reserves virtual address space internally; enforce the 1-GiB bound on sampled RSS instead.
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))


def read_process_rss(pid: int) -> int:
    try:
        status = pathlib.Path("/proc/{}/status".format(pid)).read_text(encoding="utf-8")
    except (FileNotFoundError, ProcessLookupError, PermissionError):
        return 0
    for line in status.splitlines():
        if line.startswith("VmRSS:"):
            fields = line.split()
            return int(fields[1]) * 1024 if len(fields) >= 2 else 0
    return 0


def process_tree_rss(pid: int, seen: set[int] | None = None) -> int:
    if seen is None:
        seen = set()
    if pid in seen:
        return 0
    seen.add(pid)
    total = read_process_rss(pid)
    children_path = pathlib.Path("/proc/{0}/task/{0}/children".format(pid))
    try:
        children = children_path.read_text(encoding="utf-8").split()
    except (FileNotFoundError, ProcessLookupError, PermissionError):
        children = []
    for child in children:
        try:
            total += process_tree_rss(int(child), seen)
        except ValueError:
            continue
    return total


def run_node_bounded(command: list[str], timeout_seconds: int, rss_limit_bytes: int) -> dict:
    started = time.monotonic()
    process = subprocess.Popen(
        command,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        preexec_fn=apply_node_cpu_limit,
        start_new_session=True,
    )
    peak_rss = 0
    failure = None
    while process.poll() is None:
        current_rss = process_tree_rss(process.pid)
        peak_rss = max(peak_rss, current_rss)
        elapsed = time.monotonic() - started
        if current_rss > rss_limit_bytes:
            failure = "sampled RSS exceeded {} bytes".format(rss_limit_bytes)
        elif elapsed > timeout_seconds:
            failure = "watchdog exceeded {} seconds".format(timeout_seconds)
        if failure:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            break
        time.sleep(0.05)
    stdout, stderr = process.communicate()
    elapsed = time.monotonic() - started
    if failure:
        raise RuntimeError("B07 Node resource guard: " + failure)
    return {
        "returncode": process.returncode,
        "stdout": stdout,
        "stderr": stderr,
        "elapsed_seconds": round(elapsed, 6),
        "peak_sampled_rss_bytes": peak_rss,
        "rss_limit_bytes": rss_limit_bytes,
        "timeout_seconds": timeout_seconds,
    }


def run_capture(command: list[str], timeout: int, out: pathlib.Path, label: str) -> dict:
    started = time.monotonic()
    result = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=timeout,
        preexec_fn=apply_limits,
    )
    elapsed = time.monotonic() - started
    (out / (label + ".stdout.txt")).write_text(result.stdout, encoding="utf-8")
    (out / (label + ".stderr.txt")).write_text(result.stderr, encoding="utf-8")
    require(result.returncode == 0, "{} exited {}".format(label, result.returncode))
    return {
        "command": command,
        "exit_code": result.returncode,
        "elapsed_seconds": round(elapsed, 6),
        "stdout_sha256": sha256(result.stdout.encode("utf-8")),
        "stderr_sha256": sha256(result.stderr.encode("utf-8")),
    }


def validate_manifest(manifest: dict) -> None:
    require(manifest.get("candidate_id") == "OPTION_B_B07_FAILURE_MATRIX_V1", "B07 candidate ID mismatch")
    require(manifest.get("project_id") == PROJECT, "B07 project ID mismatch")
    require(manifest.get("branch") == BRANCH, "B07 branch mismatch")
    require(manifest.get("scope") == "QA_HARNESS_ONLY_NOT_PRODUCTION_ABI", "B07 scope mismatch")
    require(manifest.get("status") == "FAILURE_MATRIX_CANDIDATE_NOT_STAGE02_ACCEPTANCE",
            "B07 status mismatch")
    require([case["id"] for case in manifest.get("test_cases", [])] == EXPECTED_CASES,
            "B07 case matrix mismatch")
    require(manifest.get("failure_classes") == EXPECTED_CLASSES, "B07 failure classes mismatch")
    require(manifest.get("failure_output_contract") == {
        "success": False, "date": None, "fields": None, "fabricated_date": False
    }, "B07 no-fabricated-date contract mismatch")
    require(manifest.get("probe", {}).get("timeout_control_ms") == 500, "B07 timeout control drift")
    require(manifest.get("probe", {}).get("memory_initial_pages") == 1, "B07 fixture initial memory drift")
    require(manifest.get("probe", {}).get("memory_max_pages") == 1, "B07 fixture maximum memory drift")
    require(manifest.get("limits", {}).get("rss_limit_bytes") == 1024 ** 3, "B07 sampled RSS limit drift")
    b06 = manifest.get("based_on_b06", {})
    require(b06.get("candidate_id") == "OPTION_B_B06_SLOTS_ONLY_V1", "B06 prerequisite candidate mismatch")
    require(b06.get("candidate_manifest_git_blob") == B06_MANIFEST_BLOB, "B06 candidate manifest pin mismatch")
    require(b06.get("tested_head") == "ac6d16c010df152cbe19c17099828345f0dc48f6", "B06 tested HEAD mismatch")
    require(b06.get("run_id") == 47418706021 and b06.get("job_id") == 145341210483,
            "B06 completed run/job receipt mismatch")
    require(b06.get("conclusion") == "success", "B06 prerequisite is not completed success")
    require(b06.get("artifact_id") == 15883859150, "B06 artifact ID mismatch")
    require(len(b06.get("artifact_sha256", "")) == 64, "B06 artifact SHA256 missing")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence_dir")
    args = parser.parse_args()
    os.chdir(ROOT)

    out = pathlib.Path(args.evidence_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)

    manifest_path = ROOT / MANIFEST_REL
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes.decode("utf-8"))
    validate_manifest(manifest)

    head_sha = git("rev-parse", "HEAD")
    branch_name = git("branch", "--show-current")
    require(branch_name == BRANCH, "wrong checked-out branch: " + branch_name)
    if os.environ.get("GITHUB_REF_NAME"):
        require(os.environ["GITHUB_REF_NAME"] == BRANCH, "workflow branch mismatch")
    if os.environ.get("GITHUB_SHA"):
        require(os.environ["GITHUB_SHA"] == head_sha, "checkout HEAD differs from GITHUB_SHA")

    pins = {
        MANIFEST_REL: MANIFEST_BLOB,
        PROBE_REL: PROBE_BLOB,
        NODE_REL: NODE_BLOB,
        CONTRACT_REL: CONTRACT_BLOB,
        B06_MANIFEST_REL: B06_MANIFEST_BLOB,
        **SOURCE_PINS,
    }
    for path, expected_blob in pins.items():
        actual_blob = git("rev-parse", "HEAD:" + path)
        require(actual_blob == expected_blob, "pinned blob mismatch for {}: {}".format(path, actual_blob))

    wat2wasm_version = subprocess.check_output(["wat2wasm", "--version"], text=True).strip()
    wasm_validate_version = subprocess.check_output(["wasm-validate", "--version"], text=True).strip()
    node_version = subprocess.check_output(["node", "--version"], text=True).strip()

    probe_path = ROOT / PROBE_REL
    wasm_path = out / "stage02_b07_failure_probe.wasm"
    compile_receipt = run_capture(
        ["wat2wasm", str(probe_path), "-o", str(wasm_path)],
        manifest["limits"]["runner_watchdog_seconds"],
        out,
        "wat2wasm",
    )
    validate_receipt = run_capture(
        ["wasm-validate", str(wasm_path)],
        manifest["limits"]["runner_watchdog_seconds"],
        out,
        "wasm-validate",
    )

    node_script = ROOT / NODE_REL
    node_command = [
        "node",
        "--max-old-space-size={}".format(manifest["limits"]["node_heap_limit_mib"]),
        str(node_script),
        str(wasm_path),
        str(manifest_path),
    ]
    node_result = run_node_bounded(
        node_command,
        manifest["limits"]["runner_watchdog_seconds"],
        manifest["limits"]["rss_limit_bytes"],
    )
    elapsed = node_result["elapsed_seconds"]
    (out / "failure-matrix.stdout.jsonl").write_text(node_result["stdout"], encoding="utf-8")
    (out / "failure-matrix.stderr.txt").write_text(node_result["stderr"], encoding="utf-8")
    require(node_result["returncode"] == 0, "B07 Node matrix exited {}".format(node_result["returncode"]))

    records = [json.loads(line) for line in node_result["stdout"].splitlines() if line.strip()]
    case_records = [record for record in records if "case" in record]
    summaries = [record for record in records if record.get("gate") == "B07_FAILURE_MATRIX_PASS"]
    require(len(case_records) == 10 and len(summaries) == 1, "B07 output cardinality mismatch")
    summary = summaries[0]
    require([record["case"] for record in case_records] == EXPECTED_CASES, "B07 result case order mismatch")
    require(sorted(set(record["status"] for record in case_records)) == sorted(EXPECTED_CLASSES),
            "B07 result classes mismatch")
    for record in case_records:
        require(record.get("success") is False, "failure result unexpectedly succeeded: " + record["case"])
        require(record.get("date") is None, "failure result fabricated a date: " + record["case"])
        require(record.get("fields") is None, "failure result fabricated fields: " + record["case"])
        require(record.get("fabricated_date") is False, "failure result fabricated a date: " + record["case"])
    for record in case_records[:5]:
        require(record["status"] == "INVALID_LENGTH", "invalid length case misclassified")
        require(record["detail"]["memory_touched"] is False, "invalid length touched memory")
    require(case_records[5]["status"] == "POINTER_OUT_OF_MEMORY", "pointer span misclassified")
    require(case_records[6]["status"] == "POINTER_OUT_OF_MEMORY", "pointer load misclassified")
    require("memory access out of bounds" in case_records[6]["detail"]["runtime_error"].lower(),
            "pointer load did not produce an out-of-bounds runtime error")
    require(case_records[7]["status"] == "RESOURCE_EXHAUSTED" and
            case_records[7]["detail"]["grow_result"] == -1, "resource exhaustion was not distinct")
    require(case_records[8]["status"] == "TRAP" and
            "unreachable" in case_records[8]["detail"]["runtime_error"].lower(),
            "explicit trap was not distinct")
    require(case_records[9]["status"] == "TIMEOUT" and
            case_records[9]["detail"]["child_exit_status"] is None,
            "timeout was not classified by the watchdog")
    require(summary.get("no_fabricated_dates") is True, "B07 no-fabricated-date summary failed")
    require(summary.get("public_error_abi_declared") is False, "B07 must not declare a public ABI")
    require(summary.get("stage02_accepted") is False, "B07 must not accept Stage02")

    receipt = {
        "project_id": PROJECT,
        "branch": BRANCH,
        "head_sha": head_sha,
        "candidate_id": manifest["candidate_id"],
        "manifest_git_blob": MANIFEST_BLOB,
        "manifest_sha256": sha256(manifest_bytes),
        "probe_git_blob": PROBE_BLOB,
        "probe_wat_sha256": sha256(probe_path.read_bytes()),
        "probe_wasm_sha256": sha256(wasm_path.read_bytes()),
        "probe_wasm_bytes": wasm_path.stat().st_size,
        "tool_versions": {
            "wat2wasm": wat2wasm_version,
            "wasm_validate": wasm_validate_version,
            "node": node_version,
        },
        "compile": compile_receipt,
        "validate": validate_receipt,
        "native": {
            "command": node_command,
            "exit_code": node_result["returncode"],
            "elapsed_seconds": elapsed,
            "timeout_seconds": node_result["timeout_seconds"],
            "rss_limit_bytes": node_result["rss_limit_bytes"],
            "peak_sampled_rss_bytes": node_result["peak_sampled_rss_bytes"],
            "stdout_sha256": sha256(node_result["stdout"].encode("utf-8")),
            "stderr_sha256": sha256(node_result["stderr"].encode("utf-8")),
        },
        "cases": case_records,
        "summary": summary,
        "based_on_b06": manifest["based_on_b06"],
        "production_source_modified": False,
        "public_error_abi_declared": False,
        "stage02_accepted": False,
        "stage03_opened": False,
        "main_merge_release": False,
    }
    (out / "failure-matrix-results.json").write_text(
        json.dumps({"cases": case_records, "summary": summary}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (out / "candidate-receipt.json").write_text(
        json.dumps(receipt, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (out / "identity.txt").write_text(
        "PROJECT_ID={}\nBRANCH={}\nHEAD_SHA={}\nCANDIDATE_ID={}\nB06_RUN_ID={}\nB06_ARTIFACT_ID={}\n".format(
            PROJECT, BRANCH, head_sha, manifest["candidate_id"],
            manifest["based_on_b06"]["run_id"], manifest["based_on_b06"]["artifact_id"]
        ),
        encoding="utf-8",
    )

    summary_output = {
        "project_id": PROJECT,
        "branch": BRANCH,
        "head_sha": head_sha,
        "candidate_id": manifest["candidate_id"],
        "gate": summary["gate"],
        "cases": len(case_records),
        "failure_classes": summary["failure_classes"],
        "no_fabricated_dates": summary["no_fabricated_dates"],
        "native_exit_code": node_result["returncode"],
        "native_elapsed_seconds": elapsed,
        "native_peak_sampled_rss_bytes": node_result["peak_sampled_rss_bytes"],
        "stage02_accepted": False,
    }
    (out / "summary.json").write_text(
        json.dumps(summary_output, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    source_paths = [
        MANIFEST_REL, PROBE_REL, NODE_REL, CONTRACT_REL, B06_MANIFEST_REL,
        "oracle/normative_calendar_wide.wat", "src/monster_bootstrap.wat", "src/wide_integer.wat",
        "candidates/option-b/alias_safe_residue.wat",
        "tests/stage02_b06_boundary_oracle.py", "tests/stage02_calendar_weave_independent_oracle.py",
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
