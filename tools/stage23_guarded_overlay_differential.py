#!/usr/bin/env python3
"""One bounded integrated op40 differential using the QA-only op41/op42 overlay."""
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import time

import stage23_differential as differential
import stage23_measure as measure

E = Path("evidence/stage23_guarded_overlay")
SOURCE_BLOB = "1e8de1147ba46cd0eb75a47f24673bbd9783946f"
BOOTSTRAP_BLOB = "f3e51dabc3c4afc95ad75ea79c572f5024f75a38"
RUNTIME_PIN = "eb3135565a8670cced3f6bbca4dbf7b014c45634"
LIMIT = 2 * 1024**3
FILES = (
    "src/bigint.false",
    "src/monster_bootstrap.false",
    "tools/stage23_measure.py",
    "tools/preintegration_op57_design_oracle.mjs",
    "tools/stage23_differential.py",
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def main():
    pin = os.environ["SOURCE_PIN"]
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() == pin
    assert os.environ["RUNTIME_PIN"] == RUNTIME_PIN
    assert (E / "runtime_observed.txt").read_text().strip() == RUNTIME_PIN

    source_hashes = {}
    for name in FILES:
        data = Path(name).read_bytes()
        assert data == subprocess.check_output(["git", "show", pin + ":" + name])
        source_hashes[name] = sha(data)

    bigint = Path("src/bigint.false").read_bytes()
    bootstrap = Path("src/monster_bootstrap.false").read_text()
    assert git_blob(bigint) == SOURCE_BLOB
    assert git_blob(bootstrap.encode()) == BOOTSTRAP_BLOB

    manifest = json.loads((E / "manifest.json").read_text())
    overlay_path = E / "overlay_monster_bootstrap.false"
    overlay = overlay_path.read_text()
    assert manifest["project_id"] == "PC-BRANCH-FALSE-ARABIC"
    assert manifest["source_blob"] == SOURCE_BLOB
    assert manifest["bootstrap_blob"] == BOOTSTRAP_BLOB
    assert manifest["reverse_diff_exact"] is True
    assert manifest["redirected_static_save_sites"] == 19
    assert sha(overlay.encode()) == manifest["overlay_sha256"]
    patched_bootstrap = bootstrap.replace("25h", "41h")
    assert overlay.startswith(patched_bootstrap + "\n")
    assert overlay.count("41h") == 19
    assert overlay.count("25h") == 2
    assert overlay.count("42h") == 1
    assert overlay.count("z;41=") == 1
    assert overlay.count("z;42=") == 1

    # Independent JS BigInt/Python model remains the oracle; only the production
    # op40 execution image is the audited temporary overlay.
    stones, rows = differential.oracle()
    row = rows[0]
    instrumented, inline_checks, scalar_checks = differential.instrument(overlay, stones, row)
    body, outer_checks = measure.fixture(row)
    program = bigint + b"\n" + instrumented.encode("utf-8") + b"\n" + body.encode("utf-8")
    program_path = E / "integrated_op40_guarded.false"
    program_path.write_bytes(program)
    (E / "integrated_op40_guarded.sha256").write_text(sha(program) + "\n")

    frame_dir = E / "framing"
    frame_dir.mkdir(parents=True, exist_ok=True)
    measure.E = frame_dir
    measure.framing_preflight()

    started = time.monotonic()
    time_path = E / "integrated_time.txt"
    cmd = ["/usr/bin/time", "-v", "-o", str(time_path), "upstream/false_int", "-e", str(program_path)]
    with subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
        preexec_fn=measure.limits
    ) as proc:
        try:
            stdout, stderr = proc.communicate(timeout=600)
            exit_code = proc.returncode
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            stdout, stderr = proc.communicate()
            exit_code = 124
    elapsed = time.monotonic() - started

    (E / "integrated_stdout.bin").write_bytes(stdout)
    (E / "integrated_stderr.bin").write_bytes(stderr)
    (E / "integrated_exit_code.txt").write_text(str(exit_code) + "\n")
    heap_cells = measure.parse_heap(stdout)
    time_text = time_path.read_text() if time_path.exists() else ""
    match = re.search(r"Maximum resident set size \(kbytes\):\s*(\d+)", time_text)
    peak_rss_kib = int(match.group(1)) if match else None
    passed = (
        exit_code == 0
        and not stderr
        and heap_cells is not None
        and heap_cells > 0
        and peak_rss_kib is not None
        and 0 < peak_rss_kib <= LIMIT // 1024
        and elapsed <= 600
    )
    receipt = {
        "project_id": "PC-BRANCH-FALSE-ARABIC",
        "workflow_head": pin,
        "source_blob": SOURCE_BLOB,
        "bootstrap_blob": BOOTSTRAP_BLOB,
        "source_sha256": source_hashes,
        "runtime_pin": RUNTIME_PIN,
        "overlay_sha256": sha(overlay.encode()),
        "redirected_static_save_sites": 19,
        "oracle_pair": [str(x) for x in row["pair"]],
        "scalar_checkpoints": scalar_checks,
        "inline_cell_shape_assertions": inline_checks,
        "outer_assertions": outer_checks,
        "program_sha256": sha(program),
        "stdout_sha256": sha(stdout),
        "stderr_sha256": sha(stderr),
        "exit_code": exit_code,
        "elapsed_seconds": round(elapsed, 3),
        "heap_cells": heap_cells,
        "peak_rss_kib": peak_rss_kib,
        "address_space_limit_bytes": LIMIT,
        "timeout_seconds": 600,
        "integrated_op40_differential_pass": passed,
        "stage_acceptance": False,
        "production_promotion": False,
        "full_stage23_acceptance": False,
    }
    (E / "integrated_receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({
        "exit_code": exit_code,
        "elapsed_seconds": round(elapsed, 3),
        "peak_rss_kib": peak_rss_kib,
        "heap_cells": heap_cells,
        "scalar_checkpoints": scalar_checks,
        "inline_cell_shape_assertions": inline_checks,
        "outer_assertions": outer_checks,
        "integrated_op40_differential_pass": passed,
        "stage_acceptance": False,
    }, ensure_ascii=False))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
