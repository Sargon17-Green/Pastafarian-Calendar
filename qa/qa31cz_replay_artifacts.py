#!/usr/bin/env python3
"""Reproduce the QA31CZ CI report offline from two frozen Actions ZIPs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
HEAD = "4526a6bfbe79b0800b5a3994fd96efe52094c59c"
RUNTIME_HEAD = "7b5b8ea9731a9cdc95af87276b5ca4520a29dac9"
TRACE_ZIP = "8897479c647ff4e967ec09b62db41fd9487e6fc6f5dcad6c695e9069bb7b3661"
RUNTIME_ZIP = "160a5d6b07d33b2df0a54a117f1fa304e8ea5d91a70683abfba3ef1edd3c681d"
RUNTIME_SHA = "e72d8beec82082134a752c9e23f131092bf1fe9e0f39d2c20c9de25bfbcfd4ac"
AUDIT_SHA = "3080784823e3550dd74e7d8265a1fd94694f0bac4660eeca1ab6ce12f5d09047"
AUDITOR = "qa/qa31cz_independent_provenance_auditor.py"
PINS = {
    AUDITOR: "3e829b256de566f90b92390d1e8f1c3719faa42e",
    "src/work_counts.b98": "7418e1ec5fe88fe5c14b75710dea2d5607527f28",
    "reference/work_counts.b98": "f941efc793c9eee4accf5d03873f8ed029b16725",
    "reference/save.b98": "7b5e79aa6e2bfb636717cb018a3db6a13fb2bb44",
    "qa/stage1_native_diverse_geometry.py": "bb626658309627704d0cdd2c162a1bdd16e1ad10",
    "qa/stage1_native_current_fork_route_differential.py": "3cedb2b0a35efac51dc53e75c2590d31fe538185",
    "qa/qa31cy_independent_telemetry_core.py": "896312cb0f6387d21bddc5c4b12b953a1b2c73ec",
    "qa/qa31cy_conditional_operands.py": "c0eabc60d9f42debca9da15df06f217323dbb1a4",
    "qa/qa31cy_direct_successor.py": "c3fec8effb049a5fb0f52271410b56ae31f5e050",
    "qa/qa31cy_gate_receipt.py": "e83e4e76cbef6f47a602456094e45e9935bf8d56",
    "qa/qa31cy_mode_successor.py": "a4128c67883fe9577ee94d60e03cd98b444b0558",
    "qa/qa31cy_scan_dispatch_oracle.py": "a28d95823574c0fa435f44b18003d8b9a8130246",
}
# The workflow creates these files after it freezes the pre-audit manifest.
# The empty bind-mount placeholder is part of the final artifact's evidence.
AFTER_FREEZE = {"AUDITOR_EXIT_CODE.txt", "auditor.log", "final_audit.json",
                "pyfunge-0.5rc2.tar.gz"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def save_report(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as saved:
        temp = Path(saved.name)
    try:
        temp.write_bytes(data)
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def verify_zip(path, digest, entries):
    with path.open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == digest,
                f"archive SHA-256 mismatch: {path.name}")
    with ZipFile(path) as archive:
        names = archive.namelist()
        require(len(names) == len(set(names)) == entries and archive.testzip() is None,
                f"archive inventory/CRC mismatch: {path.name}")


def stage_inputs(traces, runtime_zip, directory):
    run_dir = directory / "run"
    run_dir.mkdir()
    with ZipFile(traces) as archive:
        manifest = archive.read("SHA256SUMS").splitlines(keepends=True)
        seen = set()
        before = []
        for line in manifest:
            digest, relative = line.rstrip(b"\n").split(b"  ./", 1)
            name = relative.decode("ascii")
            require(name not in seen, f"duplicate manifest entry: {name}")
            data = archive.read(name)
            require(hashlib.sha256(data).hexdigest().encode() == digest, name)
            seen.add(name)
            if name not in AFTER_FREEZE:
                target = run_dir / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                before.append(line)
        require(seen == set(archive.namelist()) - {"SHA256SUMS"} and
                AFTER_FREEZE <= seen and len(before) == 73, "manifest coverage")
        require(archive.read("pyfunge-0.5rc2.tar.gz") == b"", "runtime placeholder")
        require(archive.read("WORKFLOW_HEAD.txt").decode().strip() == HEAD, "workflow HEAD")
        expected = archive.read("final_audit.json")
        require(hashlib.sha256(expected).hexdigest() == AUDIT_SHA, "archived report")
        (run_dir / "SHA256SUMS").write_bytes(b"".join(before))

    name = "PyFunge-0.5-rc2.tar.gz"
    with ZipFile(runtime_zip) as archive:
        runtime = archive.read(name)
        require(len(runtime) == 31652 and hashlib.sha256(runtime).hexdigest() == RUNTIME_SHA,
                "runtime archive SHA-256/size")
        require(archive.read("SHA256SUMS").decode().split() == [RUNTIME_SHA, name] and
                archive.read("candidate_blob.txt").decode().strip() == PINS["src/work_counts.b98"] and
                archive.read("head_sha.txt").decode().strip() == RUNTIME_HEAD and
                archive.read("exit_code.txt").strip() == b"0", "runtime provenance")
        runtime_path = directory / name
        runtime_path.write_bytes(runtime)
    return run_dir, runtime_path, expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("traces", type=Path, help="Actions artifact 15872282615")
    parser.add_argument("runtime", type=Path, help="Actions artifact 15236247519")
    parser.add_argument("--output", type=Path, required=True, help="reproduced audit JSON")
    args = parser.parse_args()
    for name, pin in PINS.items():
        data = (ROOT / name).read_bytes()
        blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        require(blob == pin, f"Git blob mismatch: {name}")
    verify_zip(args.traces, TRACE_ZIP, 78)
    verify_zip(args.runtime, RUNTIME_ZIP, 10)
    with tempfile.TemporaryDirectory(prefix="qa31cz-replay-") as temp:
        work = Path(temp)
        run, runtime, expected = stage_inputs(args.traces, args.runtime, work)
        result = work / "replay.json"
        with (work / "auditor.log").open("w+") as log:
            command = [sys.executable, "-E", "-B", "-s", str(ROOT / AUDITOR),
                       "--run-dir", str(run), "--head", HEAD, "--runtime", str(runtime),
                       "--output", str(result)]
            process = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                     timeout=300, check=False)
            if process.returncode:
                log.seek(0)
                raise RuntimeError(f"auditor exit {process.returncode}\n{log.read()[-4000:]}")
        replay = result.read_bytes()
        require(replay == expected, "replay report differs from CI")
        report = json.loads(replay)
        require(report["overall_pass"] is True and report["stage1_accepted"] is False,
                "unexpected result scope")
        save_report(args.output, replay)
        print(f"QA31CZ exact offline replay PASS | {len(PINS)} Git blobs | "
              f"77 final / 73 pre-audit entries | {len(replay)} identical bytes | SHA-256 {AUDIT_SHA}")


if __name__ == "__main__":
    main()
