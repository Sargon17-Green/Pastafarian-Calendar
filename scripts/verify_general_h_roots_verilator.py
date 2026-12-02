#!/usr/bin/env python3
"""QA-only Verilator full root gate for generalized Native H.

Compiles the exact pinned SystemVerilog H bench with Verilator and checks all
11 canonical and synthetic root fixtures, including the maximum geometry.
Retains the independent 3431-record table check and all five negative controls. It never runs Foundation H45 and never claims Stage1 acceptance.
"""
from __future__ import annotations

import argparse
import itertools
import os
import signal
import json
import pathlib
import shutil
import subprocess
import time

from verify_general_h_roots import BENCH_BLOB as ORIGINAL_BENCH_BLOB, ORACLE_BLOB, VECTORS, brute, git_blob, root, sha
from verify_general_h_lex_chain import verify_table

VERILATOR_BENCH_BLOB = "0bbb2058b35171a2d9baabcccdb36b2a43a726c0"

ROOT_CASES = tuple(name for name, lengths in sorted(VECTORS, key=lambda pair: sum(itertools.accumulate(v - 1 for v in pair[1])) + len(pair[1])))
NEGATIVES = (
    ("zero_months", "0\n", "GENERAL_H_MONTH_COUNT"),
    ("short_month", "1 3\n", "GENERAL_H_LENGTH"),
    ("long_month", "1 124\n", "GENERAL_H_LENGTH"),
    ("too_many_months", "48\n", "GENERAL_H_MONTH_COUNT"),
    ("trailing", "1 4 5\n", "GENERAL_H_TRAILING_GEOMETRY"),
)


def require(ok: bool, message: str) -> None:
    if not ok:
        raise RuntimeError(message)


def run(command: list[str], log_path: pathlib.Path, seconds: int) -> tuple[int | str, float]:
    started = time.monotonic()
    with log_path.open("wb") as output:
        process = subprocess.Popen(
            command,
            stdout=output,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            rc = process.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
            output.write(b"\nTIMEOUT_PROCESS_GROUP_KILLED\n")
            return "TIMEOUT", round(time.monotonic() - started, 3)
    return rc, round(time.monotonic() - started, 3)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=pathlib.Path)
    parser.add_argument("--compile-timeout", type=int, default=900)
    parser.add_argument("--case-timeout", type=int, default=900)
    args = parser.parse_args()

    output = args.directory.resolve()
    output.mkdir(parents=True, exist_ok=False)
    require(shutil.which("verilator") is not None, "Verilator absent")
    require(shutil.disk_usage(output).free >= 2 * 1024**3, "less than 2 GiB free")

    tests = pathlib.Path(__file__).resolve().parent.parent / "tests"
    bench = tests / "tb_weave_native_general_h_verilator.sv"
    original_bench = tests / "tb_weave_native_general_h.sv"
    require(git_blob(original_bench.read_bytes()) == ORIGINAL_BENCH_BLOB, "original general H bench blob mismatch")
    require(git_blob(bench.read_bytes()) == VERILATOR_BENCH_BLOB, "Verilator general H bench blob mismatch")

    version = subprocess.run(["verilator", "--version"], capture_output=True, text=True, check=True)
    (output / "verilator.version").write_text(version.stdout + version.stderr, encoding="utf-8")

    by_name = dict(VECTORS)
    require(len(VECTORS) == len(by_name) == len(ROOT_CASES) == 11 and set(ROOT_CASES) == set(by_name), "canonical case coverage mismatch")
    manifest: dict[str, object] = {
        "scope": "VERILATOR_GENERAL_H_ALL_ROOTS_HOST_GEOMETRY_ONLY_STAGE1_NOT_ACCEPTED",
        "benchBlob": VERILATOR_BENCH_BLOB,
        "oracleBlob": ORACLE_BLOB,
        "cases": [],
        "negative": {},
    }
    manifest_path = output / "manifest.json"

    for name in ROOT_CASES:
        lengths = by_name[name]
        value, records = root(lengths)
        require(0 < value.bit_length() <= 32095, f"root bit bound: {name}")
        if name in ("one_min", "two_min", "three_min"):
            require(value == brute(lengths), f"independent small root mismatch: {name}")
        expected = value.to_bytes(4096, "big")
        geometry = (" ".join(map(str, [len(lengths), *lengths])) + "\n").encode()
        (output / f"{name}.geometry").write_bytes(geometry)
        (output / f"{name}.expected").write_bytes(expected)
        manifest["cases"].append({
            "name": name,
            "months": len(lengths),
            "days": sum(lengths),
            "records": records,
            "root_bits": value.bit_length(),
            "geometry_sha256": sha(geometry),
            "expected_root_sha256": sha(expected),
            "native": "NOT_RUN",
        })
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    mdir = output / "obj_dir"
    executable = mdir / "Vtb_weave_native_general_h"
    compile_log = output / "compile.log"
    compile_cmd = [
        "verilator", "--binary", "--timing", "-Wno-fatal", "-j", "2",
        "--top-module", "tb_weave_native_general_h", "--Mdir", str(mdir), str(bench),
    ]
    rc, elapsed = run(compile_cmd, compile_log, args.compile_timeout)
    manifest["compile"] = {"exit": rc, "seconds": elapsed}
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    require(rc == 0 and executable.is_file(), f"Verilator compile failed or executable missing: {rc}")

    for entry in manifest["cases"]:
        name = entry["name"]
        actual = output / f"{name}.actual"
        log = output / f"{name}.log"
        command = [
            str(executable),
            f"+geometry={output / (name + '.geometry')}",
            f"+root={actual}",
        ]
        table = None
        if name == "max_months_min":
            table = output / f"{name}.table"
            command.append(f"+table={table}")
        rc, elapsed = run(command, log, args.case_timeout)
        expected = (output / f"{name}.expected").read_bytes()
        marker = (
            f"GENERAL_H_CANDIDATE_PASS months={entry['months']} days={entry['days']} "
            f"records={entry['records']} root_bits={entry['root_bits']}"
        )
        content = log.read_text(encoding="utf-8", errors="replace")
        ok = rc == 0 and content.splitlines().count(marker) == 1 and actual.is_file() and actual.read_bytes() == expected
        entry.update({
            "native": "PASS" if ok else "TIMEOUT" if rc == "TIMEOUT" else "FAIL",
            "exit": rc,
            "seconds": elapsed,
            "actual_root_sha256": sha(actual.read_bytes()) if actual.is_file() else None,
        })
        if table is not None:
            table_result = verify_table(table, by_name[name], expected)
            entry["table_verification"] = table_result
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        require(ok, f"Native Verilator H mismatch/failure: {name}; exit={rc}; log={log}")

    for name, geometry_text, marker in NEGATIVES:
        geometry = output / f"{name}.geometry"
        actual = output / f"{name}.actual"
        log = output / f"{name}.log"
        geometry.write_text(geometry_text, encoding="ascii")
        if actual.exists():
            actual.unlink()
        rc, elapsed = run([
            str(executable), f"+geometry={geometry}", f"+root={actual}"
        ], log, 30)
        content = log.read_text(encoding="utf-8", errors="replace")
        ok = isinstance(rc, int) and rc != 0 and marker in content and not actual.exists()
        manifest["negative"][name] = {"status": "PASS" if ok else "FAIL", "exit": rc, "seconds": elapsed}
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        require(ok, f"negative control failed: {name}; exit={rc}; log={log}")

    print("VERILATOR_GENERAL_H_ALL_ROOTS_PASS positive=11 negatives=5 table_records=3431 MAX_GEOMETRY=47x5778 STAGE1_NOT_ACCEPTED")


if __name__ == "__main__":
    main()
