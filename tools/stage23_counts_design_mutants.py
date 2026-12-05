#!/usr/bin/env python3
"""Check the old_epoch and old_direction design witnesses at the first integrated op40 counts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import subprocess
import time
from zipfile import ZipFile

SOURCE = "422874de123623dc262eecc80e3624fc9f02c281"
RUNTIME = "eb3135565a8670cced3f6bbca4dbf7b014c45634"
BASE_ARCHIVE = "dfa87bdff3c8c1b7ceb477804593da7a7d98c18c3a4ca370e5a6adada589d700"
BASE_PROGRAM = "e0adca3a3ecb4b4ad9a3d418b0874c8ab3edfe31c4e350a983f9df8e329e4dff"
BINARY = "a514687e12a8b400a678319b019edd59d98aa82ec3f41303ed67c3f2e78e2c0f"
LOCATION = "stage23_full_differential_batch/instrumented_00/"
EPOCH = -15055671
AFTER_COUNTS = b"x;f;!y:\n"
MUTATIONS = {
    "old_epoch": (b"z;b:15055671_a;!b;0h;!!s:", b"z;b:15055671a;!b;0h;!!s:", "S23_DIFF_COUNTS_1_CELL_1"),
    "old_direction": (b"2t:r;0>[3t:]?r;0<[1t:]?", b"1t:r;0>[2t:]?r;0<[3t:]?", "S23_DIFF_COUNTS_5"),
}
AS_LIMIT = 2 * 1024**3
WATCHDOG = 600


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def positive_cells(number):
    digits = []
    while number:
        number, digit = divmod(number, 512)
        digits.append(digit)
    return [1, len(digits), *digits]


def predicted_counts(name):
    # Same-day input at the canonical epoch. Under the sign mutation both dates precede +15055671.
    origin = -EPOCH if name == "old_epoch" else EPOCH
    delta = EPOCH - origin
    day_count = 2 * delta + 1 if delta >= 0 else -2 * delta
    return [day_count, day_count, 1, 2 * day_count, 1 if name == "old_direction" else 2]


def observation(name, counts):
    # Read only through the returned descriptor. Each comparison consumes every temporary.
    lines = [b'y;g;!5=~["S23_WITNESS_BAD_COUNT"0 0/]?']
    for field, value in enumerate(counts, 1):
        slot = f"y;{field}+g;!"
        checks = [(slot, value)] if field == 5 else [
            (slot + f"{cell}+g;!", v) for cell, v in enumerate(positive_cells(value))
        ]
        for expr, expected in checks:
            lines.append(f'{expr}{expected}=~["S23_WITNESS_BAD_VALUE"0 0/]?'.encode())
    lines.append(f'"S23_WITNESS_{name};"'.encode())
    return b"\n".join(lines) + b"\n"


def inputs(archive):
    require(sha(archive.read_bytes()) == BASE_ARCHIVE, "Accepted baseline archive SHA mismatch")
    with ZipFile(archive) as z:
        require(len(z.infolist()) == 55 and z.testzip() is None, "Baseline archive CRC")
        receipt = json.loads(z.read(LOCATION + "receipt.json"))
        program = z.read(LOCATION + "program.false")
        bootstrap = z.read(LOCATION + "source/src/monster_bootstrap.false")
        runtime = z.read("runtime_build/false_int")
        raw_oracle = z.read(LOCATION + "original_oracle.json")
        stdout = z.read(LOCATION + "stdout.txt")
        stderr = z.read(LOCATION + "stderr.txt")
    require(receipt["workflow_head"] == "b3c32f9e2e20b1447086078706e3d3a723f5445e"
            and str(receipt["github_run_id"]) == "47045618178" and receipt["probe_pass"]
            and receipt["exit_code"] == 0 and receipt["scalar_checkpoints"] == 318
            and receipt["mode"] == "instrumented" and receipt["pair_index"] == 0
            and receipt["pair"] == [EPOCH, EPOCH] and receipt["source_lock"] == SOURCE
            and receipt["runtime_pin"] == RUNTIME, "Wrong accepted control")
    require(sha(runtime) == receipt["runtime_binary_sha256"] == BINARY and
            sha(program) == receipt["program_sha256"] == BASE_PROGRAM, "Baseline executable/program")
    require(sha(bootstrap) == "71c50735f6476656317a89dc6f9c8e38e834b372523e7475a449364a0c6ef518",
            "Production source pin")
    match = re.fullmatch(rb"S23_HEAP_BITS_LSB=([01]+);S23_FULL_PATH_OK", stdout)
    require(not stderr and match and int(match[1][::-1], 2) == receipt["heap_cells"]
            and sha(stdout) == receipt["stdout_sha256"] and sha(stderr) == receipt["stderr_sha256"],
            "Archived positive control streams")
    require(sha(raw_oracle) == "56362391fd13b8db95c4801c7a48e8046431627580c7c66f00dc42e08dacfcd5",
            "Independent witness file SHA")
    return program, bootstrap, runtime, json.loads(raw_oracle)


def prepare(program, bootstrap, oracle, name):
    old, new, failure = MUTATIONS[name]
    require(bootstrap.count(old) == program.count(old) == 1 and new not in bootstrap and new not in program,
            "Production edit must be unique")
    w = oracle["mutants"][name]
    baseline = oracle["records"][0]
    require(w["case"] == 0 and list(map(int, w["pair"])) == [EPOCH, EPOCH]
            and list(map(int, baseline["counts"])) == [1, 1, 1, 2, 2]
            and w["expected"] == [baseline["finalBowls"], baseline["returnOrder"]]
            and w["expected"] != w["wrong"], "Independent full-output witness")
    counts = predicted_counts(name)
    add = observation(name, counts)
    mutated = program.replace(old, new, 1)
    require(mutated.count(AFTER_COUNTS) == 1 and add not in mutated, "Integrated observation anchor")
    native = mutated.replace(AFTER_COUNTS, AFTER_COUNTS + add, 1)
    require(native.replace(add, b"", 1) == mutated and mutated.replace(new, old, 1) == program,
            "Two-layer byte reversal")
    reject_line, = (line for line in native.splitlines() if b'"' + failure.encode() + b'"' in line)
    pos = native.splitlines().index(reject_line) + 1
    return native, dict(case=name, counts=counts, first_mismatch=failure,
                        first_expected=1 if name == "old_epoch" else 2,
                        first_mutated=len(positive_cells(counts[0]))-2 if name == "old_epoch" else counts[4],
                        expected_line=reject_line.decode(), expected_line_number=pos,
                        witness_output="S23_WITNESS_"+name+";"+failure,
                        mutation_only_sha256=sha(mutated), program_sha256=sha(native),
                        oracle_first_bowl_expected=w["expected"][0][0], oracle_first_bowl_wrong=w["wrong"][0][0])


def process(binary, path, folder):
    def limits():
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_AS, (AS_LIMIT, AS_LIMIT))

    start = time.monotonic()
    with (folder / "stdout.bin").open("wb") as out, (folder / "stderr.bin").open("wb") as err:
        with subprocess.Popen([str(binary), "-e", str(path)], stdout=out, stderr=err,
                              preexec_fn=limits, start_new_session=True) as child:
            try:
                while True:
                    pid, status, stats = os.wait4(child.pid, os.WNOHANG)
                    if pid:
                        child.returncode = os.waitstatus_to_exitcode(status)
                        break
                    if time.monotonic() - start >= WATCHDOG:
                        raise TimeoutError("Design mutant exceeded the Stage23 process budget")
                    time.sleep(0.01)
            finally:
                if child.returncode is None:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    child.wait()
    return child.returncode, time.monotonic() - start, stats.ru_maxrss


def run(archive, output):
    output.mkdir(parents=True, exist_ok=False)
    program, bootstrap, runtime, oracle = inputs(archive)
    binary = (output / "false_int").resolve()
    binary.write_bytes(runtime)
    binary.chmod(0o700)
    shutil.copyfile(archive, output / "accepted_pair0.zip")
    receipt = dict(project_id="PC-BRANCH-FALSE-ARABIC", workflow_head=os.environ["GITHUB_SHA"],
                   run_id=os.environ["GITHUB_RUN_ID"], job=os.environ["GITHUB_JOB"],
                   source_lock=SOURCE, runtime_pin=RUNTIME, runtime_binary_sha256=BINARY,
                   base_archive_sha256=BASE_ARCHIVE, base_program_sha256=BASE_PROGRAM,
                   watchdog_seconds=WATCHDOG, address_space_bytes=AS_LIMIT, stage_acceptance=False,
                   positive_control_reused=True, cases=[], completed=False)
    for name in MUTATIONS:
        folder = output / name
        folder.mkdir()
        native, case = prepare(program, bootstrap, oracle, name)
        path = folder / "program.false"
        path.write_bytes(native)
        receipt["cases"].append(case)
        save(output / "receipt.json", receipt)
        code, elapsed, rss = process(binary, path, folder)
        stdout = (folder / "stdout.bin").read_bytes()
        stderr = (folder / "stderr.bin").read_bytes()
        lines = stderr.decode().splitlines()
        line = case["expected_line"]
        where = f"{re.escape(str(path))}:{case['expected_line_number']}:" + r"([1-9][0-9]*): error: divide by zero"
        matched = re.fullmatch(where, lines[0]) if len(lines) == 3 else None
        passed = bool(code == 1 and elapsed <= WATCHDOG and 0 < rss <= AS_LIMIT // 1024
                      and stdout == case["witness_output"].encode() and matched
                      and lines[1] == line and lines[2] == " "*(int(matched[1])-1) + "^"
                      and int(matched[1]) == line.index("/") + 1)
        case.update(exit_code=code, elapsed_seconds=elapsed, peak_rss_kib=rss,
                    stdout_sha256=sha(stdout), stderr_sha256=sha(stderr), detected=passed)
        save(output / "receipt.json", receipt)
        print(json.dumps(case, sort_keys=True), flush=True)
        require(passed, "Expected witnessed arithmetic rejection did not match")
    receipt["completed"] = True
    save(output / "receipt.json", receipt)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("evidence", type=Path)
    args = p.parse_args()
    run(args.archive, args.evidence)
