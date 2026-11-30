#!/usr/bin/env python3
"""Bounded QA-only Stage23 full interleaving and conditional retained double-full.

The first gate executes the exact MIN/MAX 46-step op40 interleaving with the
QA-only guarded SAVE overlay and re-reads the full result after a later call.
A second two-full-call candidate is always prepared, but executes only when the
measured first-run time/address-space projection leaves explicit headroom.
No production source is edited or promoted; no stage acceptance is implied.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import time

import stage23_measure as measure
import stage23_differential as differential

E = Path("evidence/stage23_guarded_full_interleave")
PREP = Path("prepared/stage23_replay_mutant_prepare")
BASELINE = Path("baseline")
OVERLAY = Path("evidence/stage23_guarded_overlay")
SOURCE_LOCK = "422874de123623dc262eecc80e3624fc9f02c281"
RUNTIME_PIN = "eb3135565a8670cced3f6bbca4dbf7b014c45634"
PREP_PROGRAM_SHA = "b02b8d24649189785874b463e000a98479c360cd6dafee9542d2b57b4ec93b38"
BASELINE_ARTIFACT_SHA = "b25a63ef974f01a4591258e6cced31b199b1e8788cbe38ae9c7b497ef1fdc656"
BASELINE_HEAP_CELLS = 81582728
BASELINE_ELAPSED = 569.238
LIMIT = 2 * 1024**3
TIMEOUT = 600
HEADROOM = 256 * 1024**2


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def eq_line(expr, want, tag):
    expected = measure.lit(want) if isinstance(want, int) else want
    return expr + "r:r;" + expected + '-0=~["' + tag + '"0 0/]?'


def neq_line(expr, other_expr, tag):
    return expr + "r:r;" + other_expr + '-0=["' + tag + '"0 0/]?'


def make_output_recheck(row, root_handle, base_handle, prefix, bowls_var, order_var,
                        temp_var, compare_to=None, check_inputs=False):
    lines = []
    count = 0

    def eq(expr, want, tag):
        nonlocal count
        lines.append(eq_line(expr, want, tag))
        count += 1

    def neq(expr, other_expr, tag):
        nonlocal count
        lines.append(neq_line(expr, other_expr, tag))
        count += 1

    lines.append(f"{root_handle};1+g;!{bowls_var}:{root_handle};2+g;!{order_var}:")
    eq(f"{root_handle};g;!", 2, prefix + "_ROOT_LENGTH")
    eq(f"{bowls_var};g;!", 6, prefix + "_BOWLS_LENGTH")
    eq(f"{order_var};g;!", 6, prefix + "_ORDER_LENGTH")
    for j, value in enumerate(map(int, row["finalBowls"]), 1):
        lines.append(f"{bowls_var};{j}+g;!{temp_var}:")
        lines.append(f'{temp_var};{base_handle};<["{prefix}_BOWL_{j}_FRESH"0 0/]?')
        count += 1
        for p in range(1, j):
            neq(f"{bowls_var};{p}+g;!", f"{temp_var};", f"{prefix}_BOWL_{j}_ALIAS_{p}")
        for i, want in enumerate(measure.limbs(value)):
            eq(f"{temp_var};{i}+g;!", want, f"{prefix}_BOWL_{j}_CELL_{i}")
    for j, want in enumerate(row["returnOrder"], 1):
        eq(f"{order_var};{j}+g;!", want, f"{prefix}_ORDER_{j}")
    if compare_to:
        neq(f"{root_handle};", compare_to, prefix + "_NOT_ALIASED")
    if check_inputs:
        cells = []

        def alloc(values):
            p = len(cells)
            cells.extend(values)
            return p

        c, t = map(int, row["pair"])
        handles = [alloc(measure.limbs(c)), alloc(measure.limbs(t))]
        arg = alloc(handles)
        for i, value in enumerate(cells):
            expected = f"x;{value}+" if i >= arg else value
            eq(f"x;{i}+g;!", expected, f"{prefix}_INPUT_{i}")
    return "\n".join(lines), count


def mark_before(body, anchor, marker):
    assert body.count(anchor) == 1, anchor
    return body.replace(anchor, f'"{marker};"\n' + anchor, 1)


def mark_after(body, anchor, marker):
    assert body.count(anchor) == 1, anchor
    return body.replace(anchor, anchor + f'\n"{marker};"', 1)


def run_native(program_path, label):
    started = time.monotonic()
    samples = []
    stdout_path = E / f"{label}_stdout.txt"
    stderr_path = E / f"{label}_stderr.txt"
    with stdout_path.open("wb") as out, stderr_path.open("wb") as err:
        with subprocess.Popen(["stdbuf", "-o0", "upstream/false_int", "-e", str(program_path)],
                              stdout=out, stderr=err, start_new_session=True,
                              preexec_fn=measure.limits) as proc:
            while proc.poll() is None:
                elapsed = time.monotonic() - started
                if elapsed >= TIMEOUT:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()
                    code = 124
                    break
                try:
                    status = Path(f"/proc/{proc.pid}/status").read_text()
                    rss = next((x for x in status.splitlines() if x.startswith("VmRSS:")), None)
                    vm = next((x for x in status.splitlines() if x.startswith("VmSize:")), None)
                except (FileNotFoundError, ProcessLookupError):
                    rss = vm = None
                samples.append({
                    "elapsed": round(elapsed, 3), "rss": rss, "vm": vm,
                    "stdout": stdout_path.read_bytes().decode("ascii", errors="replace")[:8192]
                })
                time.sleep(min(1, max(0, TIMEOUT - elapsed)))
            else:
                code = proc.returncode
    elapsed = time.monotonic() - started
    stdout, stderr = stdout_path.read_bytes(), stderr_path.read_bytes()
    rss_values = [int(x["rss"].split()[1]) for x in samples if x["rss"]]
    vm_values = [int(x["vm"].split()[1]) for x in samples if x["vm"]]
    peak_rss = max(rss_values, default=0)
    peak_vm = max(vm_values, default=0)
    heap_match = re.search(rb"S23_HEAP_BITS_LSB=([01]{1,31});S23_FULL_PATH_OK", stdout)
    heap_cells = int(heap_match.group(1)[::-1], 2) if heap_match else None
    return {
        "exit_code": code,
        "elapsed_seconds": round(elapsed, 3),
        "stdout": stdout,
        "stderr": stderr,
        "stdout_sha256": sha(stdout),
        "stderr_sha256": sha(stderr),
        "heap_cells": heap_cells,
        "peak_sampled_rss_kib": peak_rss,
        "peak_sampled_vm_kib": peak_vm,
        "samples": samples,
        "stdout_path": str(stdout_path),
        "stderr_path": str(stderr_path),
    }


def main():
    E.mkdir(parents=True, exist_ok=False)
    pin = os.environ["SOURCE_PIN"]
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() == pin
    assert subprocess.check_output(["git", "symbolic-ref", "--short", "HEAD"], text=True).strip() == "FALSE+العربية"
    assert subprocess.check_output(["git", "-C", "source_lock", "rev-parse", "HEAD"], text=True).strip() == SOURCE_LOCK
    assert os.environ["RUNTIME_PIN"] == RUNTIME_PIN
    assert os.environ["SOURCE_LOCK_COMMIT"] == SOURCE_LOCK
    assert int(os.environ["TIMEOUT_SECONDS"]) == TIMEOUT
    assert int(os.environ["ADDRESS_SPACE_LIMIT_BYTES"]) == LIMIT
    assert (OVERLAY / "runtime_observed.txt").read_text().strip() == RUNTIME_PIN
    runtime_binary_sha = sha(Path("upstream/false_int").read_bytes())
    assert sha((OVERLAY / "false_int").read_bytes()) == runtime_binary_sha

    prep = json.loads((PREP / "receipt.json").read_text())
    assert prep["project_id"] == "PC-BRANCH-FALSE-ARABIC"
    assert prep["source_pin"] == SOURCE_LOCK and prep["runtime_pin"] == RUNTIME_PIN
    assert prep["timeout_seconds"] == TIMEOUT and prep["address_space_limit_bytes"] == LIMIT
    for name, digest in prep["source_sha256"].items():
        data = (PREP / "source" / name).read_bytes()
        locked = (Path("source_lock") / name).read_bytes()
        git_data = subprocess.check_output(["git", "-C", "source_lock", "show", SOURCE_LOCK + ":" + name])
        assert sha(data) == digest and data == locked == git_data

    baseline = json.loads((BASELINE / "receipt.json").read_text())
    assert baseline["project_id"] == "PC-BRANCH-FALSE-ARABIC"
    assert baseline["source_pin"] == SOURCE_LOCK and baseline["runtime_pin"] == RUNTIME_PIN
    assert baseline["program_sha256"] == PREP_PROGRAM_SHA
    assert baseline["heap_cells"] == BASELINE_HEAP_CELLS
    assert baseline["elapsed_seconds"] == BASELINE_ELAPSED
    assert baseline["exit_code"] == 0 and baseline["passed"] is True
    assert baseline["exact_original"] is True and baseline["retained_heap_double_full_assessed"] is False
    assert baseline["address_space_limit_bytes"] == LIMIT and baseline["timeout_seconds"] == TIMEOUT
    (E / "baseline_receipt.json").write_bytes((BASELINE / "receipt.json").read_bytes())
    (E / "preparation_receipt.json").write_bytes((PREP / "receipt.json").read_bytes())

    # Independent oracle: Python BigInt model checked against the pinned JS design oracle.
    root = Path.cwd()
    os.chdir(root / "source_lock")
    try:
        stones, rows = differential.oracle()
    finally:
        os.chdir(root)
    row = rows[1]
    expected = json.loads((PREP / "expected.json").read_text())
    assert row == expected
    assert row["pair"] == [-(1 << 63), (1 << 63) - 1]
    assert row["finalBowls"][0] == 108913163550045184146698385533806010700
    assert row["returnOrder"] == [6, 1, 2, 3, 4, 5]

    # Independently recompute exact SAVE-call and op19 counts from the same-branch audit model.
    audit_raw = subprocess.check_output(["node", "qa/stage23_allocation_audit_model.js"], text=True, timeout=30)
    audit = json.loads(audit_raw)
    assert audit["op19"] == 5648 and audit["total"] == 3591
    (E / "allocation_audit_model.json").write_text(json.dumps(audit, indent=2) + "\n")

    # Verify the exact preparation fixture and temporary guarded overlay.
    entry = next(x for x in prep["entries"] if x["name"] == "interleaving")
    original = (PREP / "interleaving.false").read_bytes()
    assert sha(original) == PREP_PROGRAM_SHA == entry["program_sha256"]
    assert entry["assertions_prepared"] == 183 and entry["native_executed"] is False
    bigint = (Path("source_lock") / "src/bigint.false").read_bytes()
    bootstrap = (Path("source_lock") / "src/monster_bootstrap.false").read_bytes()
    assert git_blob(bigint) == "1e8de1147ba46cd0eb75a47f24673bbd9783946f"
    assert git_blob(bootstrap) == "f3e51dabc3c4afc95ad75ea79c572f5024f75a38"
    prefix = bigint + b"\n" + bootstrap + b"\n"
    assert original.startswith(prefix)
    body = original[len(prefix):].decode("utf-8")

    manifest = json.loads((OVERLAY / "manifest.json").read_text())
    overlay_bootstrap = (OVERLAY / "overlay_monster_bootstrap.false").read_bytes()
    generator_blob = subprocess.check_output(["git", "rev-parse", pin + ":qa/stage23_guarded_overlay.js"], text=True).strip()
    candidate_blob = subprocess.check_output(["git", "rev-parse", pin + ":qa/stage23_save_fold_candidate.js"], text=True).strip()
    assert manifest["project_id"] == "PC-BRANCH-FALSE-ARABIC"
    assert manifest["candidate_generator_blob"] == candidate_blob
    assert manifest["source_blob"] == git_blob(bigint)
    assert manifest["bootstrap_blob"] == git_blob(bootstrap)
    assert manifest["runtime_pin"] == RUNTIME_PIN
    assert manifest["redirected_static_save_sites"] == 19
    assert manifest["reverse_diff_exact"] is True
    assert manifest["production_source_modified"] is False
    assert manifest["production_op25_modified"] is False
    assert manifest["guard_overhead_cells"] == 24 and manifest["fold_cell_limit"] == 160
    assert manifest["total_cell_limit_per_call"] == 184
    assert sha(overlay_bootstrap) == manifest["overlay_sha256"]
    assert overlay_bootstrap.startswith(bootstrap.replace(b"25h", b"41h") + b"\n")
    assert overlay_bootstrap.count(b"41h") == 19 and overlay_bootstrap.count(b"42h") == 1

    # Single-full interleaving: original small/full/small calls plus a new post-call
    # re-read of the full result graph and all original inputs after the second small call.
    retained_block, retained_assertions = make_output_recheck(
        row, "o", "y", "S23_RETAINED_FULL", "v", "u", "t", compare_to="d;", check_inputs=True
    )
    single_body = body
    anchor = "S23_INTER_SECOND_ARG"
    assert single_body.count(anchor) == 1
    pos = single_body.index(anchor)
    line_end = single_body.index("\n", pos)
    single_body = (
        single_body[:line_end + 1]
        + '"S23_GUARDED_RETAINED_FULL_RECHECK_BEGIN;"\n'
        + retained_block + "\n"
        + '"S23_GUARDED_RETAINED_FULL_RECHECK_OK;"\n'
        + single_body[line_end + 1:]
    )
    single_body = mark_before(single_body, "k;l:\nz;e:1a;!", "S23_GUARDED_INTERLEAVE_START")
    single_body = mark_after(single_body, 'd;6+g;!6-0=~["S23_INTER_FIRST_BEFORE_6"0 0/]?', "S23_GUARDED_PRECALL_OK")
    single_body = mark_before(single_body, "b;40h;!!o:", "S23_GUARDED_FULL_BEFORE")
    single_body = mark_after(single_body, "b;40h;!!o:", "S23_GUARDED_FULL_RETURN")
    single_body = mark_before(single_body, "m;34h;!!p:", "S23_GUARDED_POSTCALL_BEFORE")
    single_body = mark_after(single_body, "m;34h;!!p:", "S23_GUARDED_POSTCALL_RETURN")
    single_body = mark_before(single_body, 'z;r:"S23_HEAP_BITS_LSB="', "S23_GUARDED_ASSERTIONS_OK")
    single_program = bigint + b"\n" + overlay_bootstrap + b"\n" + single_body.encode("utf-8")
    single_path = E / "guarded_interleaving.false"
    single_path.write_bytes(single_program)

    # Prepare a true two-full-call program using the same MIN/MAX input. The second
    # op40 must allocate a distinct fresh result; both result graphs are re-read.
    second_block, second_assertions = make_output_recheck(
        row, "p", "n", "S23_DOUBLE_SECOND", "s", "w", "q", compare_to="l;", check_inputs=False
    )
    first_after_block, first_after_assertions = make_output_recheck(
        row, "o", "y", "S23_DOUBLE_FIRST_AFTER_SECOND", "v", "u", "t", compare_to="l;", check_inputs=True
    )
    double_lines = [
        "b;q:", "o;m:", "z;n:", "n;c:", "d;l:", '"S23_GUARDED_DOUBLE_SECOND_FULL_BEFORE;"',
        "b;40h;!!p:", '"S23_GUARDED_DOUBLE_SECOND_FULL_RETURN;"',
        'p;n;<["S23_DOUBLE_SECOND_ROOT_FRESH"0 0/]?',
        'n;o;<["S23_DOUBLE_FIRST_BEFORE_SECOND"0 0/]?',
        neq_line("p;", "o;", "S23_DOUBLE_ROOTS_DISTINCT"),
        'k;l;-0=~["S23_DOUBLE_SECOND_FRAME"0 0/]?',
        "b;q;-0=~[\"S23_DOUBLE_SECOND_ARG_REGISTER\"0 0/]?",
        "o;m;-0=~[\"S23_DOUBLE_FIRST_ROOT_REGISTER\"0 0/]?",
        "n;c;-0=~[\"S23_DOUBLE_HEAP_BASE_REGISTER\"0 0/]?",
        '"S23_DOUBLE_SECOND_OUTPUT_RECHECK_BEGIN;"',
        second_block,
        '"S23_DOUBLE_FIRST_OUTPUT_RECHECK_BEGIN;"',
        first_after_block,
        neq_line("s;", "v;", "S23_DOUBLE_BOWLS_TABLES_DISTINCT"),
        neq_line("w;", "u;", "S23_DOUBLE_ORDER_TABLES_DISTINCT"),
        eq_line("l;g;!", 6, "S23_DOUBLE_PRE_SMALL_LENGTH"),
        eq_line("e;g;!", 1, "S23_DOUBLE_FIRST_ARG_FINAL"),
    ]
    double_lines.extend(neq_line(f"s;{j}+g;!", f"v;{j}+g;!", f"S23_DOUBLE_BOWL_HANDLE_{j}_DISTINCT")
                        for j in range(1, 7))
    double_lines.extend(eq_line(f"l;{i}+g;!", value, f"S23_DOUBLE_PRE_SMALL_CELL_{i}")
                        for i, value in enumerate([1, 2, 3, 4, 5, 6], 1))
    double_lines.append(eq_line("d;", "l;", "S23_DOUBLE_PRE_SMALL_REGISTER_PRESERVED"))
    double_lines.append('"S23_GUARDED_DOUBLE_RETAINED_OK;"')
    double_block = "\n".join(double_lines)
    double_body = body
    start = double_body.index("z;m:720a;!")
    marker = "S23_INTER_FIRST_ARG_FINAL"
    marker_pos = double_body.index(marker, start)
    end_line = double_body.index("\n", marker_pos)
    double_body = double_body[:start] + double_block + double_body[end_line + 1:]
    double_body = mark_before(double_body, "k;l:\nz;e:1a;!", "S23_GUARDED_DOUBLE_INTERLEAVE_START")
    double_body = mark_before(double_body, "b;40h;!!o:", "S23_GUARDED_DOUBLE_FIRST_FULL_BEFORE")
    double_body = mark_after(double_body, "b;40h;!!o:", "S23_GUARDED_DOUBLE_FIRST_FULL_RETURN")
    double_body = mark_before(double_body, 'z;r:"S23_HEAP_BITS_LSB="', "S23_GUARDED_DOUBLE_ASSERTIONS_OK")
    double_program = bigint + b"\n" + overlay_bootstrap + b"\n" + double_body.encode("utf-8")
    double_path = E / "retained_double_full_candidate.false"
    double_path.write_bytes(double_program)

    (E / "single_program.sha256").write_text(sha(single_program) + "\n")
    (E / "double_program.sha256").write_text(sha(double_program) + "\n")
    (E / "oracle.json").write_text(json.dumps(row, indent=2) + "\n")
    (E / "expected.json").write_bytes((PREP / "expected.json").read_bytes())
    (E / "overlay_manifest.json").write_bytes((OVERLAY / "manifest.json").read_bytes())
    runtime_dir = E / "runtime_source"
    runtime_dir.mkdir(exist_ok=True)
    for name in ("src/token.h", "src/slice.h", "src/stack.c", "src/storage.c"):
        data = (Path("evidence/stage23_guarded_overlay/upstream") / name).read_bytes()
        dest = runtime_dir / Path(name).name
        dest.write_bytes(data)
    (E / "token_size.txt").write_bytes((OVERLAY / "token_size.txt").read_bytes())
    for name in ("src/bigint.false", "src/monster_bootstrap.false", "tools/stage23_measure.py",
                 "tools/stage23_differential.py", "tools/preintegration_op57_design_oracle.mjs"):
        data = (Path("source_lock") / name).read_bytes()
        dest = E / "source" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)

    measure.E = E / "framing"
    measure.E.mkdir(parents=True, exist_ok=True)
    measure.framing_preflight()

    single = run_native(single_path, "single_full_interleaving")
    single_markers = [
        "S23_GUARDED_INTERLEAVE_START", "S23_GUARDED_PRECALL_OK",
        "S23_GUARDED_FULL_BEFORE", "S23_GUARDED_FULL_RETURN",
        "S23_GUARDED_POSTCALL_BEFORE", "S23_GUARDED_POSTCALL_RETURN",
        "S23_GUARDED_RETAINED_FULL_RECHECK_BEGIN", "S23_GUARDED_RETAINED_FULL_RECHECK_OK",
        "S23_GUARDED_ASSERTIONS_OK", "S23_FULL_PATH_OK"
    ]
    single_positions = [single["stdout"].find(x.encode()) for x in single_markers]
    single_pass = (
        single["exit_code"] == 0 and not single["stderr"] and single["heap_cells"] is not None
        and all(x >= 0 for x in single_positions) and single_positions == sorted(single_positions)
        and single["elapsed_seconds"] <= TIMEOUT
        and 0 < single["peak_sampled_rss_kib"] <= LIMIT // 1024
        and 0 < single["peak_sampled_vm_kib"] <= LIMIT // 1024
    )
    (E / "single_full_samples.json").write_text(json.dumps(single["samples"], indent=2) + "\n")
    single_report = {k: v for k, v in single.items() if k not in ("stdout", "stderr", "samples", "stdout_path", "stderr_path")}
    single_report.update({
        "stdout": single["stdout"].decode("ascii", errors="replace"),
        "progress_markers": single_markers,
        "progress_marker_positions": single_positions,
        "original_assertions": 183,
        "additional_retained_full_assertions": retained_assertions,
        "retained_full_result_rechecked_after_second_small_call": single_pass,
        "one_boundary_full_interleaving_with_guarded_overlay_pass": single_pass,
    })
    (E / "single_full_receipt.json").write_text(json.dumps(single_report, indent=2) + "\n")
    if not single_pass:
        final = {
            "project_id": "PC-BRANCH-FALSE-ARABIC", "workflow_head": pin,
            "source_lock_commit": SOURCE_LOCK, "runtime_pin": RUNTIME_PIN,
            "single_full": single_report, "double_full_candidate_sha256": sha(double_program),
            "double_full_native_executed": False, "stage_acceptance": False,
            "production_promotion": False,
        }
        (E / "receipt.json").write_text(json.dumps(final, indent=2) + "\n")
        print(json.dumps(final), flush=True)
        raise SystemExit(1)

    # Dynamic preflight based on the measured guarded full run, with 256 MiB headroom.
    token_size = (OVERLAY / "token_size.txt").read_text().strip().split()
    assert token_size == ["24", "16"], token_size
    token_bytes = int(token_size[0])
    projected_double_cells = 2 * single["heap_cells"]
    projected_double_heap_bytes = projected_double_cells * token_bytes
    projected_double_vm_bytes = single["peak_sampled_vm_kib"] * 1024 + single["heap_cells"] * token_bytes
    projected_double_seconds = 2 * single["elapsed_seconds"]
    memory_safe = max(projected_double_heap_bytes, projected_double_vm_bytes) <= LIMIT - HEADROOM
    time_safe = projected_double_seconds <= TIMEOUT - 30
    double_preflight = {
        "single_full_heap_cells_observed": single["heap_cells"],
        "single_full_elapsed_seconds_observed": single["elapsed_seconds"],
        "single_full_peak_sampled_vm_kib": single["peak_sampled_vm_kib"],
        "token_bytes": token_bytes,
        "projected_double_full_heap_cells_upper_bound": projected_double_cells,
        "projected_double_full_heap_bytes_upper_bound": projected_double_heap_bytes,
        "projected_double_full_vm_bytes_upper_bound": projected_double_vm_bytes,
        "projected_double_full_seconds_linear": projected_double_seconds,
        "address_space_limit_bytes": LIMIT,
        "required_headroom_bytes": HEADROOM,
        "memory_safe_with_headroom": memory_safe,
        "time_safe_with_headroom": time_safe,
        "double_full_native_will_run": memory_safe and time_safe,
        "projection_is_estimate_not_native_result": True,
    }
    (E / "double_full_preflight.json").write_text(json.dumps(double_preflight, indent=2) + "\n")

    double_report = None
    double_pass = False
    if memory_safe and time_safe:
        double = run_native(double_path, "retained_double_full")
        double_markers = [
            "S23_GUARDED_DOUBLE_INTERLEAVE_START", "S23_GUARDED_DOUBLE_FIRST_FULL_BEFORE",
            "S23_GUARDED_DOUBLE_FIRST_FULL_RETURN", "S23_GUARDED_DOUBLE_SECOND_FULL_BEFORE",
            "S23_GUARDED_DOUBLE_SECOND_FULL_RETURN", "S23_DOUBLE_SECOND_OUTPUT_RECHECK_BEGIN",
            "S23_DOUBLE_FIRST_OUTPUT_RECHECK_BEGIN", "S23_GUARDED_DOUBLE_RETAINED_OK",
            "S23_GUARDED_DOUBLE_ASSERTIONS_OK", "S23_FULL_PATH_OK"
        ]
        double_positions = [double["stdout"].find(x.encode()) for x in double_markers]
        double_pass = (
            double["exit_code"] == 0 and not double["stderr"] and double["heap_cells"] is not None
            and all(x >= 0 for x in double_positions) and double_positions == sorted(double_positions)
            and double["elapsed_seconds"] <= TIMEOUT
            and 0 < double["peak_sampled_rss_kib"] <= LIMIT // 1024
            and 0 < double["peak_sampled_vm_kib"] <= LIMIT // 1024
        )
        (E / "double_full_samples.json").write_text(json.dumps(double["samples"], indent=2) + "\n")
        double_report = {k: v for k, v in double.items() if k not in ("stdout", "stderr", "samples", "stdout_path", "stderr_path")}
        double_report.update({"stdout": double["stdout"].decode("ascii", errors="replace"),
                              "progress_markers": double_markers,
                              "progress_marker_positions": double_positions,
                              "second_output_assertions": second_assertions,
                              "first_output_assertions": first_after_assertions,
                              "retained_small_result_assertions": 8,
                              "first_output_rechecked_after_second_full": double_pass,
                              "two_full_calls_same_boundary_input": True})
        (E / "double_full_receipt.json").write_text(json.dumps(double_report, indent=2) + "\n")

    final = {
        "project_id": "PC-BRANCH-FALSE-ARABIC",
        "workflow_head": pin,
        "source_lock_commit": SOURCE_LOCK,
        "runtime_pin": RUNTIME_PIN,
        "runtime_binary_sha256": runtime_binary_sha,
        "preparation_program_sha256": PREP_PROGRAM_SHA,
        "preparation_run_id": 46180051751,
        "baseline_run_id": 46190011117,
        "baseline_artifact_sha256_verified_before_resume": BASELINE_ARTIFACT_SHA,
        "guarded_bootstrap_sha256": sha(overlay_bootstrap),
        "overlay_generator_blob": generator_blob,
        "candidate_generator_blob": candidate_blob,
        "oracle_pair": [str(x) for x in row["pair"]],
        "original_assertions": 183,
        "additional_retained_full_assertions": retained_assertions,
        "double_full_candidate_sha256": sha(double_program),
        "single_full": single_report,
        "double_full_preflight": double_preflight,
        "double_full_native_executed": memory_safe and time_safe,
        "double_full": double_report,
        "double_full_pass": double_pass if memory_safe and time_safe else None,
        "double_full_not_run_reason": None if memory_safe and time_safe else "NOT_RUN_RESOURCE_PREFLIGHT_OVER_BUDGET",
        "one_boundary_full_interleaving_with_guarded_overlay_pass": single_pass,
        "stage_acceptance": False,
        "production_promotion": False,
    }
    (E / "receipt.json").write_text(json.dumps(final, indent=2) + "\n")
    print(json.dumps(final), flush=True)
    if memory_safe and time_safe and not double_pass:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
