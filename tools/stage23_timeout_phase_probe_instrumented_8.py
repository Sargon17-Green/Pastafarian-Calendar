#!/usr/bin/env python3
"""QA-only marker phase-localization diagnostic for exact instrumented Stage23 pair 8."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path.cwd()
LOCK = ROOT / "source_lock"
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(LOCK / "tools"))

import stage23_differential as diff
import stage23_measure as measure
import stage23_full_differential as full

PROJECT = "PC-BRANCH-FALSE-ARABIC"
SOURCE = "422874de123623dc262eecc80e3624fc9f02c281"
RUNTIME = "eb3135565a8670cced3f6bbca4dbf7b014c45634"
HEAD_BRANCH = "FALSE+العربية"
LIMIT = 2 * 1024**3
TIMEOUT = 600
CORPUS_SHA = "76eb0d4818237ce6dda4b44696762884ca5bbbe2c3924515dd71915a265f22be"
EXTENDED_ORACLE_SHA = "6dcdb6bf4300f17f61d81a1ddcdc287b63a1af1eb51eef1f13b30dc22e9c95ba"
PAIR_INDEX = 8
EXPECTED_PAIR = [(1 << 63) - 1, (1 << 63) - 2]
EXPECTED_ORIGINAL_PROGRAM_SHA = "a679f0ef6bee00db3324de13037715f944d5e9093a80bd85387c657179c4014d"
EVIDENCE = ROOT / "evidence" / "stage23_timeout_phase_probe_instrumented_8"
PRE_OUTPUT_ANCHOR = 'z;r:"S23_HEAP_BITS_LSB="'
CLEANUP_ANCHOR = "[z;0>][%z;1-z:]#"
PRE_MARKER = "S23_PRECLEANUP_BEGIN"
CLEANUP_BEGIN_MARKER = "S23_CLEANUP_BEGIN"
CLEANUP_END_MARKER = "S23_CLEANUP_END"
MARKERS = (
    ("pre_cleanup_begin", (PRE_MARKER + ";").encode("ascii")),
    ("heap_output_begin", b"S23_HEAP_BITS_LSB="),
    ("full_path_ok", b"S23_FULL_PATH_OK"),
    ("cleanup_begin", (CLEANUP_BEGIN_MARKER + ";").encode("ascii")),
    ("cleanup_end", (CLEANUP_END_MARKER + ";").encode("ascii")),
)
QA_FILES = (
    "RUN_STAGE23.md",
    "tools/stage23_full_differential.py",
    "tools/stage23_full_differential_batch.py",
    "tools/stage23_timeout_phase_probe_instrumented_8.py",
    "tools/stage23_measure.py",
    "tools/stage23_differential.py",
    ".github/workflows/false-arabic-stage23-timeout-phase-probe-instrumented.yml",
    "qa/STAGE23_NATIVE_MATRIX_RECONCILIATION_20261205.md",
    "qa/STAGE23_TIMEOUT_PHASE_PROBE_PAIR53_20261205.md",
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args, cwd=ROOT):
    return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def verify_environment():
    head = os.environ["SOURCE_PIN"]
    assert git("rev-parse", "HEAD") == head
    assert os.environ["GITHUB_SHA"] == head
    assert os.environ["GITHUB_REF"] == "refs/heads/" + HEAD_BRANCH
    assert git("symbolic-ref", "--short", "HEAD") == HEAD_BRANCH
    assert git("rev-parse", "HEAD", cwd=LOCK) == SOURCE
    assert git("rev-parse", "HEAD", cwd=ROOT / "upstream_src") == RUNTIME
    assert os.environ["RUNTIME_PIN"] == RUNTIME
    assert Path(full.__file__).resolve() == ROOT / "tools" / "stage23_full_differential.py"
    assert Path(diff.__file__).resolve() == LOCK / "tools" / "stage23_differential.py"
    assert Path(measure.__file__).resolve() == LOCK / "tools" / "stage23_measure.py"
    assert full.diff is diff and full.measure is measure and diff.measure is measure
    assert measure.LIMIT == LIMIT and measure.RT == RUNTIME
    assert shutil.which("stdbuf"), "stdbuf is required for this isolated stdout diagnostic"
    return head


def archive_qa_source(evidence, head):
    result = {}
    for name in QA_FILES:
        data = (ROOT / name).read_bytes()
        assert data == subprocess.check_output(["git", "show", head + ":" + name], cwd=ROOT), name
        target = evidence / "qa_source" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        result[name] = sha(data)
    return result


def prepare():
    head = verify_environment()
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    assert not (EVIDENCE / "prepared.json").exists(), "Refusing to overwrite prior diagnostic evidence"
    full.E = EVIDENCE
    qa_hashes = archive_qa_source(EVIDENCE, head)

    bigint = full.pinned("src/bigint.false", "1e8de1147ba46cd0eb75a47f24673bbd9783946f")
    bootstrap = full.pinned("src/monster_bootstrap.false", "f3e51dabc3c4afc95ad75ea79c572f5024f75a38")
    js = full.pinned("tools/preintegration_op57_design_oracle.mjs", "c04b450b40ec6b093fbc48e5f4c4212c427a2eca")
    full.pinned("test/normative_reference.false")
    full.pinned("tools/stage23_measure.py")
    full.pinned("tools/stage23_differential.py")

    stones, rows, extended_sha = full.corpus(js)
    assert len(rows) == 55
    assert sha((EVIDENCE / "corpus.json").read_bytes()) == CORPUS_SHA
    assert extended_sha == EXTENDED_ORACLE_SHA
    row = rows[PAIR_INDEX]
    assert list(map(int, row["pair"])) == EXPECTED_PAIR

    instrumented, inline_assertions, scalar_count = diff.instrument(bootstrap.decode(), stones, row)
    assert scalar_count == 318
    body, outer_assertions = measure.fixture(row)
    anchor = "o;1+g;!v:o;2+g;!u:\n"
    assert body.count(anchor) == 1
    extra = [
        'v;y;<["S23_FULL_BOWLS_FRESH"0 0/]?',
        'u;y;<["S23_FULL_ORDER_FRESH"0 0/]?',
        'v;o;=["S23_FULL_BOWLS_ROOT_ALIAS"0 0/]?',
        'u;o;=["S23_FULL_ORDER_ROOT_ALIAS"0 0/]?',
    ]
    body = body.replace(anchor, anchor + "\n".join(extra) + "\n", 1)
    outer_assertions += len(extra)
    assert body.count(PRE_OUTPUT_ANCHOR) == 1
    assert body.count(CLEANUP_ANCHOR) == 1

    original_program = bigint + b"\n" + instrumented.encode("utf-8") + b"\n" + body.encode("utf-8")
    original_sha = sha(original_program)
    assert original_sha == EXPECTED_ORIGINAL_PROGRAM_SHA, (
        "Generated instrumented pair-8 fixture differs from the exact timed-out Native program",
        original_sha,
    )

    diagnostic_body = body.replace(
        PRE_OUTPUT_ANCHOR,
        '"' + PRE_MARKER + ';' + '"\n' + PRE_OUTPUT_ANCHOR,
        1,
    )
    diagnostic_body = diagnostic_body.replace(
        CLEANUP_ANCHOR,
        '"' + CLEANUP_BEGIN_MARKER + ';' + '"\n' + CLEANUP_ANCHOR
        + '\n"' + CLEANUP_END_MARKER + ';' + '"',
        1,
    )
    reverse = diagnostic_body.replace('"' + PRE_MARKER + ';' + '"\n', "", 1)
    reverse = reverse.replace('"' + CLEANUP_BEGIN_MARKER + ';' + '"\n', "", 1)
    reverse = reverse.replace('\n"' + CLEANUP_END_MARKER + ';' + '"', "", 1)
    assert reverse == body, "Marker-only reverse diff failed"

    diagnostic_program = bigint + b"\n" + instrumented.encode("utf-8") + b"\n" + diagnostic_body.encode("utf-8")
    diagnostic_sha = sha(diagnostic_program)
    (EVIDENCE / "original_program.false").write_bytes(original_program)
    (EVIDENCE / "diagnostic_program.false").write_bytes(diagnostic_program)

    measure.E = EVIDENCE / "framing"
    measure.E.mkdir(parents=True, exist_ok=True)
    measure.framing_preflight()

    probe = EVIDENCE / "unbuffered_probe.false"
    probe.write_text('"S23_UNBUFFERED_PROBE;' + '"\n', encoding="utf-8")
    probe_run = subprocess.run(
        ["stdbuf", "-o0", "upstream/false_int", "-e", str(probe)],
        capture_output=True,
        timeout=15,
        preexec_fn=measure.limits,
        check=False,
    )
    (EVIDENCE / "unbuffered_probe.stdout").write_bytes(probe_run.stdout)
    (EVIDENCE / "unbuffered_probe.stderr").write_bytes(probe_run.stderr)
    assert probe_run.returncode == 0
    assert probe_run.stdout == b"S23_UNBUFFERED_PROBE;"
    assert not probe_run.stderr

    runtime_binary = (ROOT / "upstream" / "false_int").read_bytes()
    runtime_hash = sha(runtime_binary)
    runtime_copy = EVIDENCE / "runtime_build" / "false_int"
    assert runtime_copy.is_file() and sha(runtime_copy.read_bytes()) == runtime_hash
    prepared = {
        "project_id": PROJECT,
        "status": "PREPARED_NOT_EXECUTED",
        "workflow_head": head,
        "branch": HEAD_BRANCH,
        "source_lock": SOURCE,
        "runtime_pin": RUNTIME,
        "runtime_binary_sha256": runtime_hash,
        "corpus_pairs": len(rows),
        "corpus_sha256": CORPUS_SHA,
        "extended_oracle_sha256": extended_sha,
        "pair_index": PAIR_INDEX,
        "pair": EXPECTED_PAIR,
        "mode": "instrumented",
        "scalar_checkpoints": scalar_count,
        "inline_cell_assertions": inline_assertions,
        "additional_table_assertions": len(extra),
        "outer_assertions": outer_assertions,
        "original_program_sha256": original_sha,
        "diagnostic_program_sha256": diagnostic_sha,
        "marker_only_reverse_diff": True,
        "markers": [name for name, _ in MARKERS],
        "stdout_mode": "stdbuf -o0",
        "unbuffered_probe_pass": True,
        "timeout_seconds": TIMEOUT,
        "address_space_limit_bytes": LIMIT,
        "expected_heap_cells_from_timed_out_receipt": None,
        "source_sha256": {
            str(p.relative_to(EVIDENCE / "source")): sha(p.read_bytes())
            for p in (EVIDENCE / "source").rglob("*") if p.is_file()
        },
        "qa_source_sha256": qa_hashes,
        "native_executed": False,
        "diagnostic_only": True,
        "diagnostic_pass": False,
        "stage_acceptance": False,
        "production_source_modified": False,
        "production_promotion": False,
        "retained_heap_double_full_assessed": False,
    }
    dump(EVIDENCE / "prepared.json", prepared)
    dump(EVIDENCE / "receipt.json", prepared)
    print(json.dumps(prepared, sort_keys=True), flush=True)


def proc_snapshot(pid):
    try:
        status = Path(f"/proc/{pid}/status").read_text(encoding="ascii", errors="replace")
        rss_match = re.search(r"^VmRSS:\s*(\d+)\s+kB", status, re.MULTILINE)
        vm_match = re.search(r"^VmSize:\s*(\d+)\s+kB", status, re.MULTILINE)
        stat = Path(f"/proc/{pid}/stat").read_text(encoding="ascii", errors="replace")
        fields = stat.rsplit(")", 1)[1].split()
        cpu_ticks = int(fields[11]) + int(fields[12])
        return {
            "rss_kib": int(rss_match.group(1)) if rss_match else None,
            "vm_kib": int(vm_match.group(1)) if vm_match else None,
            "cpu_ticks": cpu_ticks,
        }
    except (FileNotFoundError, ProcessLookupError, IndexError, ValueError, OSError):
        return {"rss_kib": None, "vm_kib": None, "cpu_ticks": None}


def run_native(program_path):
    started = time.monotonic()
    deadline = started + TIMEOUT
    output = bytearray()
    errors = bytearray()
    marker_events = {}
    samples = []
    timed_out = False
    pipe_drain_timeout = False
    exit_elapsed = None
    next_sample = started
    selector = selectors.DefaultSelector()

    with (EVIDENCE / "stdout.bin").open("wb") as stdout_file, \
         (EVIDENCE / "stderr.bin").open("wb") as stderr_file, \
         (EVIDENCE / "samples.jsonl").open("w", encoding="utf-8") as samples_file, \
         (EVIDENCE / "marker_events.jsonl").open("w", encoding="utf-8") as marker_file:
        with subprocess.Popen(
            ["stdbuf", "-o0", "upstream/false_int", "-e", str(program_path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0,
            start_new_session=True,
            preexec_fn=measure.limits,
        ) as process:
            for label, pipe in (("stdout", process.stdout), ("stderr", process.stderr)):
                os.set_blocking(pipe.fileno(), False)
                selector.register(pipe, selectors.EVENT_READ, label)

            drain_deadline = None
            while process.poll() is None or selector.get_map():
                now = time.monotonic()
                if process.poll() is None and now >= deadline:
                    timed_out = True
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait()
                    exit_elapsed = time.monotonic() - started
                    drain_deadline = time.monotonic() + 5.0

                if process.poll() is not None and exit_elapsed is None:
                    exit_elapsed = time.monotonic() - started
                    drain_deadline = time.monotonic() + 5.0

                if process.poll() is not None and selector.get_map() and drain_deadline is not None:
                    if time.monotonic() > drain_deadline:
                        pipe_drain_timeout = True
                        for key in list(selector.get_map().values()):
                            selector.unregister(key.fileobj)
                            key.fileobj.close()
                        break

                wait = 0.20 if process.poll() is None else 0.05
                if process.poll() is None:
                    wait = min(wait, max(0.0, deadline - now))
                events = selector.select(wait)
                for key, _ in events:
                    label = key.data
                    try:
                        chunk = os.read(key.fileobj.fileno(), 65536)
                    except BlockingIOError:
                        continue
                    if not chunk:
                        selector.unregister(key.fileobj)
                        continue

                    if label == "stdout":
                        output.extend(chunk)
                        stdout_file.write(chunk)
                        stdout_file.flush()
                        elapsed = time.monotonic() - started
                        for marker_name, token in MARKERS:
                            if marker_name not in marker_events and token in output:
                                event = {
                                    "marker": marker_name,
                                    "observed_seconds": round(elapsed, 6),
                                    "process_alive_at_observation": process.poll() is None,
                                    "stdout_bytes_observed": len(output),
                                    **proc_snapshot(process.pid),
                                }
                                marker_events[marker_name] = event
                                marker_file.write(json.dumps(event, sort_keys=True) + "\n")
                                marker_file.flush()
                    else:
                        errors.extend(chunk)
                        stderr_file.write(chunk)
                        stderr_file.flush()

                now = time.monotonic()
                if process.poll() is None and now >= next_sample:
                    sample = {
                        "elapsed_seconds": round(now - started, 6),
                        **proc_snapshot(process.pid),
                        "stdout_bytes_observed": len(output),
                    }
                    samples.append(sample)
                    samples_file.write(json.dumps(sample, sort_keys=True) + "\n")
                    samples_file.flush()
                    next_sample = now + 1.0

                if process.poll() is not None and exit_elapsed is None:
                    exit_elapsed = time.monotonic() - started

            if process.poll() is None:
                process.wait()
            if exit_elapsed is None:
                exit_elapsed = time.monotonic() - started
            code = 124 if timed_out else process.returncode

    selector.close()
    stdout = bytes(output)
    stderr = bytes(errors)
    positions = {name: stdout.find(token) for name, token in MARKERS}
    position_list = [positions[name] for name, _ in MARKERS]
    markers_ordered = all(p >= 0 for p in position_list) and position_list == sorted(position_list)

    heap_match = re.search(rb"S23_HEAP_BITS_LSB=[01]{1,31};S23_FULL_PATH_OK", stdout)
    heap_cells = measure.parse_heap(heap_match.group(0)) if heap_match else None
    rss_values = [s["rss_kib"] for s in samples if s["rss_kib"] is not None]
    vm_values = [s["vm_kib"] for s in samples if s["vm_kib"] is not None]
    peak_rss = max(rss_values, default=0)
    peak_vm = max(vm_values, default=0)

    def interval(start_name, end_name):
        if start_name not in marker_events or end_name not in marker_events:
            return None
        return round(
            marker_events[end_name]["observed_seconds"]
            - marker_events[start_name]["observed_seconds"],
            6,
        )

    full_event = marker_events.get("full_path_ok")
    cleanup_begin_event = marker_events.get("cleanup_begin")
    cleanup_end_event = marker_events.get("cleanup_end")
    flush_visible_before_cleanup = bool(
        full_event
        and cleanup_begin_event
        and full_event["process_alive_at_observation"]
        and positions["full_path_ok"] < positions["cleanup_begin"]
    )
    resource_ok = (
        0 < peak_rss <= LIMIT // 1024
        and 0 < peak_vm <= LIMIT // 1024
        and exit_elapsed <= TIMEOUT
    )
    diagnostic_pass = (
        code == 0
        and not stderr
        and heap_cells is not None
        and heap_cells > 0
        and markers_ordered
        and flush_visible_before_cleanup
        and cleanup_end_event is not None
        and resource_ok
        and not pipe_drain_timeout
    )
    if full_event and cleanup_begin_event and cleanup_end_event and code == 0:
        phase_classification = "full_path_and_cleanup_completed"
    elif full_event and cleanup_begin_event and cleanup_end_event:
        phase_classification = "cleanup_marker_completed_but_process_did_not_exit_zero"
    elif full_event and cleanup_begin_event:
        phase_classification = "full_path_reached_cleanup_but_cleanup_not_completed_by_watchdog"
    elif full_event:
        phase_classification = "full_path_output_observed_but_cleanup_begin_not_observed"
    elif timed_out:
        phase_classification = "timeout_before_full_path_output"
    else:
        phase_classification = "process_exited_before_full_path_output"


    return {
        "native_executed": True,
        "diagnostic_pass": diagnostic_pass,
        "phase_classification": phase_classification,
        "phase_probe_completed": True,
        "exit_code": code,
        "timed_out": timed_out,
        "elapsed_seconds": round(exit_elapsed, 6),
        "timeout_seconds": TIMEOUT,
        "address_space_limit_bytes": LIMIT,
        "stdout_sha256": sha(stdout),
        "stderr_sha256": sha(stderr),
        "stdout_bytes": len(stdout),
        "stderr_bytes": len(stderr),
        "heap_cells": heap_cells,
        "expected_heap_cells": None,
        "marker_positions_bytes": positions,
        "marker_events": marker_events,
        "marker_ordered": markers_ordered,
        "flush_visible_before_cleanup": flush_visible_before_cleanup,
        "intervals_seconds": {
            "pre_marker_to_full_path_ok": interval("pre_cleanup_begin", "full_path_ok"),
            "full_path_ok_to_cleanup_begin": interval("full_path_ok", "cleanup_begin"),
            "cleanup_loop": interval("cleanup_begin", "cleanup_end"),
            "cleanup_end_to_process_exit": (
                round(exit_elapsed - cleanup_end_event["observed_seconds"], 6)
                if cleanup_end_event else None
            ),
            "full_path_ok_to_process_exit": (
                round(exit_elapsed - full_event["observed_seconds"], 6)
                if full_event else None
            ),
        },
        "sample_count": len(samples),
        "peak_sampled_rss_kib": peak_rss,
        "peak_sampled_vm_kib": peak_vm,
        "pipe_drain_timeout": pipe_drain_timeout,
        "stage_acceptance": False,
        "production_source_modified": False,
        "production_promotion": False,
        "retained_heap_double_full_assessed": False,
    }


def execute():
    head = verify_environment()
    prepared_path = EVIDENCE / "prepared.json"
    assert prepared_path.is_file(), "Run --prepare-only before --execute-only"
    prepared = json.loads(prepared_path.read_text(encoding="utf-8"))
    assert prepared["project_id"] == PROJECT
    assert prepared["workflow_head"] == head
    assert prepared["source_lock"] == SOURCE and prepared["runtime_pin"] == RUNTIME
    assert prepared["pair_index"] == PAIR_INDEX and prepared["pair"] == EXPECTED_PAIR
    assert prepared["mode"] == "instrumented"
    assert prepared["original_program_sha256"] == EXPECTED_ORIGINAL_PROGRAM_SHA
    assert prepared["timeout_seconds"] == TIMEOUT
    assert prepared["address_space_limit_bytes"] == LIMIT
    assert prepared["marker_only_reverse_diff"] is True

    program_path = EVIDENCE / "diagnostic_program.false"
    program = program_path.read_bytes()
    assert sha(program) == prepared["diagnostic_program_sha256"]
    assert sha((EVIDENCE / "original_program.false").read_bytes()) == EXPECTED_ORIGINAL_PROGRAM_SHA

    report = dict(prepared)
    report.update(status="RUNNING", native_executed=True, diagnostic_pass=False)
    dump(EVIDENCE / "receipt.json", report)

    result = run_native(program_path)
    report.update(result)
    report.update(
        status="COMPLETED_DIAGNOSTIC_ONLY",
        workflow_head=head,
        stage_acceptance=False,
        production_source_modified=False,
        production_promotion=False,
    )
    dump(EVIDENCE / "receipt.json", report)
    print(json.dumps(report, sort_keys=True), flush=True)
    # A timeout is a valid diagnostic outcome. The workflow succeeds only if
    # the evidence was written; it does not turn a timeout into a Native PASS.


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--prepare-only", action="store_true")
    group.add_argument("--execute-only", action="store_true")
    args = parser.parse_args()

    if args.prepare_only:
        prepare()
    elif args.execute_only:
        execute()
    else:
        prepare()
        execute()


if __name__ == "__main__":
    main()
