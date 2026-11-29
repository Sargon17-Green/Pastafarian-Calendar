#!/usr/bin/env python3
"""Bounded Native tests for the QA-only op41/op42 guarded SAVE overlay."""
import hashlib
import json
import os
from pathlib import Path
import resource
import subprocess
import time

E = Path("evidence/stage23_guarded_overlay")
P = E / "programs"
LIMIT = 2 * 1024**3
SOURCE_BLOB = "1e8de1147ba46cd0eb75a47f24673bbd9783946f"
BOOTSTRAP_BLOB = "f3e51dabc3c4afc95ad75ea79c572f5024f75a38"
RUNTIME_PIN = "eb3135565a8670cced3f6bbca4dbf7b014c45634"
SOURCE_LOCK_COMMIT = "422874de123623dc262eecc80e3624fc9f02c281"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def limits():
    resource.setrlimit(resource.RLIMIT_AS, (LIMIT, LIMIT))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def main():
    assert os.environ["RUNTIME_PIN"] == RUNTIME_PIN
    assert os.environ["SOURCE_PIN"]
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() == os.environ["SOURCE_PIN"]
    assert subprocess.check_output(["git", "-C", "source_lock", "rev-parse", "HEAD"], text=True).strip() == SOURCE_LOCK_COMMIT
    assert (E / "runtime_observed.txt").read_text().strip() == RUNTIME_PIN

    manifest = json.loads((E / "manifest.json").read_text())
    assert manifest["project_id"] == "PC-BRANCH-FALSE-ARABIC"
    assert manifest["source_blob"] == SOURCE_BLOB
    assert manifest["bootstrap_blob"] == BOOTSTRAP_BLOB
    assert manifest["runtime_pin"] == RUNTIME_PIN
    assert manifest["redirected_static_save_sites"] == 19
    assert manifest["reverse_diff_exact"] is True
    assert manifest["production_source_modified"] is False
    assert manifest["production_op25_modified"] is False
    assert manifest["guard_overhead_cells"] == 24
    assert manifest["fold_cell_limit"] == 160
    assert manifest["total_cell_limit_per_call"] == 184

    source = Path("source_lock/src/bigint.false").read_bytes()
    bootstrap = Path("source_lock/src/monster_bootstrap.false").read_bytes()
    assert git_blob(source) == SOURCE_BLOB
    assert git_blob(bootstrap) == BOOTSTRAP_BLOB

    results = []
    for entry in manifest["tests"]:
        program = P / entry["file"]
        assert program.is_file()
        assert sha(program) == entry["sha256"]
        stdout_path = E / (program.stem + ".stdout")
        stderr_path = E / (program.stem + ".stderr")
        rss_path = E / (program.stem + ".rss_kib")
        started = time.monotonic()
        with stdout_path.open("wb") as out, stderr_path.open("wb") as err:
            proc = subprocess.run(
                [
                    "/usr/bin/time", "-f", "%M", "-o", str(rss_path),
                    "timeout", "--kill-after=2s", "15s",
                    "stdbuf", "-o0", "upstream/false_int", "-e", str(program)
                ],
                stdout=out,
                stderr=err,
                preexec_fn=limits,
                timeout=18,
                check=False
            )
        elapsed = time.monotonic() - started
        samples = []
        if rss_path.exists():
            samples = [int(x) for x in rss_path.read_text().splitlines() if x.strip().isdigit()]
        stdout = stdout_path.read_bytes()
        stderr = stderr_path.read_bytes()
        passed = (
            proc.returncode == 0
            and stdout == entry["expectedStdout"].encode()
            and not stderr
            and bool(samples)
            and 0 < samples[-1] <= LIMIT // 1024
            and elapsed <= 17
        )
        row = {
            "file": entry["file"],
            "kind": entry["kind"],
            "program_sha256": sha(program),
            "stdout_sha256": sha(stdout_path),
            "stderr_sha256": sha(stderr_path),
            "exit_code": proc.returncode,
            "elapsed_seconds": round(elapsed, 3),
            "peak_rss_kib": samples[-1] if samples else None,
            "expected_stdout": entry["expectedStdout"],
            "stdout": stdout.decode("utf-8", errors="replace"),
            "passed": passed,
            "rows": entry.get("rows"),
            "input": entry.get("input")
        }
        results.append(row)
        print(json.dumps(row, ensure_ascii=False), flush=True)

    receipt = {
        "project_id": "PC-BRANCH-FALSE-ARABIC",
        "workflow_head": os.environ["SOURCE_PIN"],
        "source_lock_commit": SOURCE_LOCK_COMMIT,
        "source_blob": SOURCE_BLOB,
        "bootstrap_blob": BOOTSTRAP_BLOB,
        "runtime_pin": RUNTIME_PIN,
        "per_program_timeout_seconds": 15,
        "address_space_limit_bytes": LIMIT,
        "redirected_static_save_sites": 19,
        "guard_overhead_cells": 24,
        "fold_cell_limit": 160,
        "total_cell_limit_per_call": 184,
        "stage_acceptance": False,
        "production_promotion": False,
        "results": results
    }
    (E / "native_receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    assert len(results) == 11
    assert all(row["passed"] for row in results), "one or more guarded-overlay Native assertions failed"


if __name__ == "__main__":
    main()
