#!/usr/bin/env python3
"""Measure GCC LTO on the exact Stage23 cleanup loop, outside the acceptance matrix."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import selectors
import shutil
import signal
import statistics
import subprocess
import tempfile
import time
from zipfile import ZipFile

RUNTIME = "eb3135565a8670cced3f6bbca4dbf7b014c45634"
INPUT_DIGEST = "c0689efdff5164bebf1567cb4ea81c2d9e5e02ee251d73ec239c33aad7a079ee"
ARCHIVE = "00c4f8856c8488ec7070722b9adba50ca455bbd6bc84e1e794561d8dce15abde"
REFERENCE = "a514687e12a8b400a678319b019edd59d98aa82ec3f41303ed67c3f2e78e2c0f"
PROGRAM = "a679f0ef6bee00db3324de13037715f944d5e9093a80bd85387c657179c4014d"
SOURCES = ("interpreter.c", "src/false.c", "utils/file.c", "src/stack.c",
           "src/slice.c", "src/storage.c", "src/token.c")
HEADERS = ("false.h", "src/code-point.h", "src/slice.h", "src/stack.h",
           "src/storage.h", "src/token.h", "utils/file.h")
LOOP = b"[z;0>][%z;1-z:]#"
BEGIN, END = b"S23_B;", b"S23_E;"
N = 1_048_576
ORDER = (("O3", "LTO"), ("LTO", "O3"), ("LTO", "O3"), ("O3", "LTO"))
LIMIT = 2 * 1024**3
PROCESS_TIMEOUT = 30


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_sources(root):
    digest = hashlib.sha256()
    for name in sorted((*SOURCES, *HEADERS)):
        digest.update(name.encode() + b"\0" + hashlib.sha256((root / name).read_bytes()).digest())
    require(digest.hexdigest() == INPUT_DIGEST, "Unexpected runtime compilation inputs")


def fixture(depth, count=None, residue=False):
    count = depth if count is None else count
    # The sentinel is below the heap. Use literal-only output, as in the frozen full fixture. Equality checks consume z and the sentinel.
    seed = f"173 0i: {depth}n: [n;i;>][0 i;1+i:]# {count}z: ".encode()
    return seed + b'"' + BEGIN + b'"' + LOOP + b'"' + END + b'"z;0=["Z0;"]?173=["S173;"]?' + (b" 1" if residue else b"") + b"\n"


def kill_group(proc):
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    proc.wait()


def execute(binary, program, work, env, limits):
    stderr_file = work / "child.stderr"
    output = bytearray()
    marks = {}
    start = time.perf_counter()
    deadline = start + PROCESS_TIMEOUT
    with stderr_file.open("wb") as errors, selectors.DefaultSelector() as selector:
        with subprocess.Popen(["stdbuf", "-o0", str(binary), "-e", str(program)],
                              stdout=subprocess.PIPE, stderr=errors, start_new_session=True,
                              preexec_fn=limits, env=env) as proc:
            try:
                selector.register(proc.stdout, selectors.EVENT_READ)
                while selector.get_map():
                    remaining = deadline - time.perf_counter()
                    if remaining <= 0 or not selector.select(remaining):
                        raise TimeoutError("Native calibration watchdog")
                    chunk = os.read(proc.stdout.fileno(), 4096)
                    if not chunk:
                        selector.unregister(proc.stdout)
                        break
                    observed = time.perf_counter() - start
                    output.extend(chunk)
                    require(len(output) <= 256, "Unexpected Native output volume")
                    for name, token in (("begin", BEGIN), ("end", END)):
                        if name not in marks and token in output:
                            marks[name] = observed
                proc.wait(timeout=max(0, deadline - time.perf_counter()))
            finally:
                if proc.poll() is None:
                    kill_group(proc)
            code = proc.returncode
    elapsed = time.perf_counter() - start
    require(marks.keys() == {"begin", "end"}, "Incomplete calibration markers")
    return {"exit": code, "stdout": output.decode("ascii"), "stderr": stderr_file.read_text(),
            "setup_s": marks["begin"], "cleanup_s": marks["end"] - marks["begin"], "wall_s": elapsed}


def probe(args, out, work):
    root = args.runtime_source.resolve()
    verify_sources(root)
    archive = args.phase_zip.read_bytes()
    require(sha(archive) == ARCHIVE, "Wrong diagnostic ZIP")
    reference = work / "reference"
    with ZipFile(args.phase_zip) as z:
        require(z.testzip() is None, "Diagnostic ZIP CRC")
        original = z.read("original_program.false")
        require(sha(original) == PROGRAM and original.endswith(LOOP + b"\n"), "Unverified cleanup tail")
        reference.write_bytes(z.read("runtime_build/false_int"))
    require(sha(reference.read_bytes()) == REFERENCE, "Wrong reference executable")
    reference.chmod(0o700)
    cpu = min(os.sched_getaffinity(0))

    def limits():
        os.sched_setaffinity(0, {cpu})
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_AS, (LIMIT, LIMIT))

    env = {"PATH": os.environ["PATH"], "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
    gcc = shutil.which("gcc", path=env["PATH"])
    require(gcc and shutil.which("stdbuf", path=env["PATH"]), "gcc and GNU stdbuf are required")
    out.update(project_id="PC-BRANCH-FALSE-ARABIC", runtime_pin=RUNTIME,
               input_digest=INPUT_DIGEST, phase_zip_sha256=ARCHIVE, base_program_sha256=PROGRAM,
               probe_script_sha256=sha(Path(__file__).read_bytes()),
               compiler=subprocess.check_output([gcc, "--version"], env=env, text=True, timeout=5).splitlines()[0],
               machine=platform.machine(), libc=platform.libc_ver(), kernel=platform.release(), cpu=cpu,
               address_space_bytes=LIMIT, timeout_seconds=PROCESS_TIMEOUT,
               timed_heap=N, controls=[], timings=[], binaries={"reference": REFERENCE})
    flags = ["-Wall", "-Wextra", "-O3", "-D_GNU_SOURCE", "-I.", "-Isrc"]
    out["build_flags"] = {"O3": flags, "LTO": flags + ["-flto=1"]}
    binaries = {"reference": reference}
    for name, opts in out["build_flags"].items():
        binary = work / name
        with subprocess.Popen([gcc, *opts, *SOURCES, "-o", str(binary)], cwd=root,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              start_new_session=True, preexec_fn=limits, env=env) as proc:
            try:
                log, _ = proc.communicate(timeout=60)
            except subprocess.TimeoutExpired:
                kill_group(proc)
                raise
        require(proc.returncode == 0, log.decode(errors="replace"))
        binaries[name] = binary
        out["binaries"][name] = sha(binary.read_bytes())

    program = work / "case.false"
    controls = [(str(n), fixture(n), 0, 173) for n in [0, 1, 7, 8, 9, 511, 512]]
    controls += [("one_drop_short", fixture(3, count=2), 1, 0),
                 ("valid_output_with_residue", fixture(3, residue=True), 1, 173)]
    for label, body, code, sentinel in controls:
        program.write_bytes(body)
        expected = (BEGIN+END).decode() + "Z0;" + ("S173;" if sentinel == 173 else "")
        for name, binary in binaries.items():
            row = execute(binary, program, work, env, limits)
            reject = "stack not empty" in row["stderr"]
            require(row["exit"] == code and row["stdout"] == expected, (label, name, row))
            require(reject if code else not row["stderr"], (label, name, row))
            out["controls"].append({"case": label, "build": name, "program_sha256": sha(body),
                                    "exit": code, "stdout": row["stdout"], "stack_not_empty": reject})
    body = fixture(N)
    program.write_bytes(body)
    out["timed_program_sha256"] = sha(body)
    ratios, total_ratios = [], []
    for pair, order in enumerate(ORDER, 1):
        rows = {}
        for name in order:
            row = execute(binaries[name], program, work, env, limits)
            require(row["exit"] == 0 and not row["stderr"] and row["stdout"] == (BEGIN+END).decode()+"Z0;S173;",
                    (name, row))
            require(row["cleanup_s"] > 0, "Timing markers coalesced in the timed case")
            rows[name] = row
            out["timings"].append({"pair": pair, "build": name, **row})
        ratios.append(rows["LTO"]["cleanup_s"] / rows["O3"]["cleanup_s"])
        total_ratios.append(rows["LTO"]["wall_s"] / rows["O3"]["wall_s"])
    median = statistics.median(ratios)
    total = statistics.median(total_ratios)
    # Predeclared screen for considering exactly one instrumented pair-8 run on this toolchain.
    out.update(paired_cleanup_ratios=ratios, median_cleanup_ratio=median, median_wall_ratio=total,
               candidate_qualifies=median <= 0.85 and sum(x < 1 for x in ratios) >= 3 and total <= 1.0,
               status="completed")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runtime-source", type=Path, required=True)
    p.add_argument("--phase-zip", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    out = {"status": "incomplete", "diagnostic_only": True, "stage_acceptance": False}
    # Reserve a new receipt so even a failed run cannot silently overwrite earlier evidence.
    with args.output.open("x", encoding="utf-8") as receipt:
        try:
            with tempfile.TemporaryDirectory() as name:
                probe(args, out, Path(name))
        except Exception as error:
            out["error"] = str(error)
            raise
        finally:
            json.dump(out, receipt, indent=2, sort_keys=True)
            receipt.write("\n")


if __name__ == "__main__":
    main()
