#!/usr/bin/env python3
"""QA-only Stage23 cleanup progress probe using a state-equivalent seeded stack."""
import difflib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import resource
import selectors
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path.cwd()
LOCK = ROOT / "source_lock"
UPSTREAM_SRC = ROOT / "upstream_src"
E = ROOT / "evidence" / "stage23_cleanup_progress"

PROJECT = "PC-BRANCH-FALSE-ARABIC"
SOURCE = "422874de123623dc262eecc80e3624fc9f02c281"
RUNTIME = "eb3135565a8670cced3f6bbca4dbf7b014c45634"
LIMIT = 2 * 1024**3
TIMEOUT = 600
PAIR_INDEX = 1
EXPECTED_HEAP_CELLS = 81582728
EXPECTED_BITS_LSB = "000100010101101100111011001"
EXPECTED_ORIGINAL_PROGRAM_SHA = "b02b8d24649189785874b463e000a98479c360cd6dafee9542d2b57b4ec93b38"
CORPUS_SHA = "76eb0d4818237ce6dda4b44696762884ca5bbbe2c3924515dd71915a265f22be"
EXTENDED_ORACLE_SHA = "6dcdb6bf4300f17f61d81a1ddcdc287b63a1af1eb51eef1f13b30dc22e9c95ba"
CLEANUP_LOOP = "[z;0>][%z;1-z:]#"
PROGRESS_STEP = 10_000_000
EXPECTED_TOKEN_SIZE = 24

BASELINE = {
    "run_id": 46190011117,
    "job_id": 141118427437,
    "artifact_id": 15281421470,
    "artifact_sha256": "b25a63ef974f01a4591258e6cced31b199b1e8788cbe38ae9c7b497ef1fdc656",
    "program_sha256": EXPECTED_ORIGINAL_PROGRAM_SHA,
    "stdout": "S23_HEAP_BITS_LSB=" + EXPECTED_BITS_LSB + ";S23_FULL_PATH_OK",
    "exit_code": 0,
    "elapsed_seconds": 569.238,
    "heap_cells": EXPECTED_HEAP_CELLS,
    "source_lock": SOURCE,
    "runtime_pin": RUNTIME,
    "diagnostic_only": True,
    "stage_acceptance": False,
}

QA_FILES = (
    "RUN_STAGE23.md",
    "tools/stage23_full_differential.py",
    "tools/stage23_replay_mutant_prepare.py",
    "tools/stage23_cleanup_progress_probe.py",
    ".github/workflows/false-arabic-stage23-cleanup-progress.yml",
    ".github/workflows/canonical-names-lock.yml",
    "qa/STAGE23_CLEANUP_PROGRESS_PROBE_20261205.md",
)

sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(LOCK / "tools"))
import stage23_differential as diff
import stage23_measure as measure


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


full = load_module("branch_stage23_full_differential", ROOT / "tools" / "stage23_full_differential.py")
replay_prep = load_module(
    "branch_stage23_replay_mutant_prepare",
    ROOT / "tools" / "stage23_replay_mutant_prepare.py",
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
    assert os.environ["GITHUB_REF"] == "refs/heads/FALSE+العربية"
    assert git("rev-parse", "HEAD", cwd=LOCK) == SOURCE
    assert git("rev-parse", "HEAD", cwd=UPSTREAM_SRC) == RUNTIME
    assert os.environ["RUNTIME_PIN"] == RUNTIME
    assert Path(diff.__file__).resolve() == LOCK / "tools" / "stage23_differential.py"
    assert Path(measure.__file__).resolve() == LOCK / "tools" / "stage23_measure.py"
    assert Path(full.__file__).resolve() == ROOT / "tools" / "stage23_full_differential.py"
    assert Path(replay_prep.__file__).resolve() == ROOT / "tools" / "stage23_replay_mutant_prepare.py"
    assert full.diff is diff and full.measure is measure and diff.measure is measure
    assert replay_prep.d is diff and replay_prep.m is measure
    assert measure.LIMIT == LIMIT and measure.RT == RUNTIME
    assert shutil.which("gcc") and shutil.which("stdbuf")
    return head


def archive_qa_source(head):
    result = {}
    for name in QA_FILES:
        data = (ROOT / name).read_bytes()
        assert data == subprocess.check_output(["git", "show", head + ":" + name], cwd=ROOT), name
        target = E / "qa_source" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        result[name] = sha(data)
    return result


def reconstruct_exact_original():
    full.E = E / "reconstruction"
    bigint = full.pinned("src/bigint.false", "1e8de1147ba46cd0eb75a47f24673bbd9783946f")
    bootstrap = full.pinned("src/monster_bootstrap.false", "f3e51dabc3c4afc95ad75ea79c572f5024f75a38")
    js = full.pinned("tools/preintegration_op57_design_oracle.mjs", "c04b450b40ec6b093fbc48e5f4c4212c427a2eca")
    for name in (
        "test/normative_reference.false",
        "tools/stage23_measure.py",
        "tools/stage23_differential.py",
    ):
        full.pinned(name)

    stones, rows, extended_sha = full.corpus(js)
    assert len(rows) == 55
    assert sha((full.E / "corpus.json").read_bytes()) == CORPUS_SHA
    assert extended_sha == EXTENDED_ORACLE_SHA
    row = rows[PAIR_INDEX]
    assert list(map(int, row["pair"])) == [-(1 << 63), (1 << 63) - 1]

    base_body, base_assertions = measure.fixture(row)
    interleaved_body, interleaving_assertions = replay_prep.interleave(base_body)
    assert base_assertions == 146
    assert interleaving_assertions == 37
    assert base_assertions + interleaving_assertions == 183
    assert base_body.count(CLEANUP_LOOP) == 1
    assert interleaved_body.count(CLEANUP_LOOP) == 1
    assert interleaved_body.splitlines()[-1] == CLEANUP_LOOP

    original_program = bigint + b"\n" + bootstrap + b"\n" + interleaved_body.encode("utf-8")
    original_sha = sha(original_program)
    assert original_sha == EXPECTED_ORIGINAL_PROGRAM_SHA, (
        "Reconstructed full interleaving fixture is not byte-identical to the accepted baseline",
        original_sha,
    )
    assert int(EXPECTED_BITS_LSB[::-1], 2) == EXPECTED_HEAP_CELLS
    assert BASELINE["heap_cells"] == EXPECTED_HEAP_CELLS
    assert BASELINE["program_sha256"] == original_sha
    (E / "original_interleaving_program.false").write_bytes(original_program)

    source_hashes = {
        str(p.relative_to(full.E / "source")): sha(p.read_bytes())
        for p in (full.E / "source").rglob("*") if p.is_file()
    }
    return {
        "original_program_sha256": original_sha,
        "base_assertions": base_assertions,
        "interleaving_assertions": interleaving_assertions,
        "total_assertions": base_assertions + interleaving_assertions,
        "corpus_pairs": len(rows),
        "corpus_sha256": CORPUS_SHA,
        "extended_oracle_sha256": extended_sha,
        "pair": row["pair"],
        "cleanup_loop": CLEANUP_LOOP,
        "cleanup_loop_occurrences": interleaved_body.count(CLEANUP_LOOP),
        "expected_heap_cells": EXPECTED_HEAP_CELLS,
        "expected_heap_bits_lsb": EXPECTED_BITS_LSB,
        "source_sha256": source_hashes,
        "baseline_native": BASELINE,
    }


def replace_once(text, old, new, label):
    count = text.count(old)
    assert count == 1, (label, count)
    return text.replace(old, new, 1)


def patch_runtime_sources():
    original = {}
    patched = {}

    for name in ("src/stack.h", "src/stack.c", "src/false.c"):
        original[name] = (UPSTREAM_SRC / name).read_text(encoding="utf-8")

    stack_h = original["src/stack.h"]
    stack_h = replace_once(
        stack_h,
        "#pragma once\n",
        "#pragma once\n\n#include <stddef.h>\n",
        "stack.h include",
    )
    stack_h += (
        "\n#ifdef STAGE23_CLEANUP_QA\n"
        "void stage23_test_seed_stack(size_t count);\n"
        "size_t stage23_test_drop_count(void);\n"
        "void stage23_test_report_final(void);\n"
        "#endif\n"
    )
    patched["src/stack.h"] = stack_h

    stack_c = original["src/stack.c"]
    stack_c = replace_once(
        stack_c,
        "#include <string.h>\n",
        "#include <string.h>\n#ifdef STAGE23_CLEANUP_QA\n#include <stdint.h>\n#endif\n",
        "stack.c test include",
    )
    hook = r'''
#ifdef STAGE23_CLEANUP_QA
static size_t stage23_test_drops;
static size_t stage23_test_expected;
static size_t stage23_test_next_progress;

void stage23_test_seed_stack(size_t count)
{
    size_t bytes;
    if (stack_.depth != 0 || stack_.stack != NULL) {
        stack_.fatal("Stage23 QA seed requires an empty stack");
    }
    if (count == 0 || count > SIZE_MAX / sizeof(*stack_.stack)) {
        stack_.fatal("Stage23 QA seed size is invalid");
    }
    bytes = count * sizeof(*stack_.stack);
    stack_.stack = (struct token *)malloc(bytes);
    if (!stack_.stack) {
        stack_.fatal("Stage23 QA seed allocation failed");
    }
    /* Zero is a valid tokNumber(0) representation: tokNumber is enum value 0. */
    memset(stack_.stack, 0, bytes);
    stack_.depth = count;
    stage23_test_expected = count;
    stage23_test_drops = 0;
    stage23_test_next_progress = 10000000;
    fprintf(stderr, "S23_CLEANUP_SEED cells=%zu token_size=%zu bytes=%zu\n",
            count, sizeof(*stack_.stack), bytes);
    fflush(stderr);
}

size_t stage23_test_drop_count(void)
{
    return stage23_test_drops;
}

void stage23_test_report_final(void)
{
    fprintf(stderr, "S23_CLEANUP_NATIVE_FINAL drops=%zu expected=%zu depth=%zu\n",
            stage23_test_drops, stage23_test_expected, stack_.depth);
    fflush(stderr);
}
#endif
'''
    stack_c = replace_once(stack_c, "} stack_;\n", "} stack_;\n" + hook, "stack.c seed hooks")
    old_drop = (
        "void stack_drop(void)\n"
        "{\n"
        "    pop();\n"
        "    slog(\"drop\", NULL);\n"
        "}\n"
    )
    new_drop = (
        "void stack_drop(void)\n"
        "{\n"
        "    pop();\n"
        "#ifdef STAGE23_CLEANUP_QA\n"
        "    ++stage23_test_drops;\n"
        "    if (stage23_test_drops == stage23_test_next_progress ||\n"
        "        stage23_test_drops == stage23_test_expected) {\n"
        "        fprintf(stderr, \"S23_CLEANUP_PROGRESS drops=%zu remaining=%zu\\n\",\n"
        "                stage23_test_drops, stack_.depth);\n"
        "        fflush(stderr);\n"
        "        stage23_test_next_progress += 10000000;\n"
        "    }\n"
        "#endif\n"
        "    slog(\"drop\", NULL);\n"
        "}\n"
    )
    stack_c = replace_once(stack_c, old_drop, new_drop, "stack_drop")
    patched["src/stack.c"] = stack_c

    false_c = original["src/false.c"]
    old_after_args = (
        "        while (config.argc-- > 0) {\n"
        "            const char *arg = *config.argv++;\n"
        "            char *end = NULL;\n"
        "            storage_set(v++, token_make_number((int)strtol(arg, &end, 0)));\n"
        "            if (end && end == arg) {\n"
        "                fatal(\"non-numeric argument\");\n"
        "            }\n"
        "        }\n\n"
        "        process(slice_make(config.str, strlen(config.str)));\n"
    )
    new_after_args = (
        "        while (config.argc-- > 0) {\n"
        "            const char *arg = *config.argv++;\n"
        "            char *end = NULL;\n"
        "            storage_set(v++, token_make_number((int)strtol(arg, &end, 0)));\n"
        "            if (end && end == arg) {\n"
        "                fatal(\"non-numeric argument\");\n"
        "            }\n"
        "        }\n\n"
        "#ifdef STAGE23_CLEANUP_QA\n"
        "        stage23_test_seed_stack((size_t)STAGE23_QA_SEED_CELLS);\n"
        "        storage_set('z', token_make_number((int)STAGE23_QA_SEED_CELLS));\n"
        "#endif\n\n"
        "        process(slice_make(config.str, strlen(config.str)));\n"
    )
    false_c = replace_once(false_c, old_after_args, new_after_args, "false.c seed injection")
    old_after_empty = (
        "        if (!stack_empty()) {\n"
        "            fatal(\"stack not empty\");\n"
        "        }\n\n"
        "        r = 0;\n"
    )
    new_after_empty = (
        "        if (!stack_empty()) {\n"
        "            fatal(\"stack not empty\");\n"
        "        }\n\n"
        "#ifdef STAGE23_CLEANUP_QA\n"
        "        if (stage23_test_drop_count() != (size_t)STAGE23_QA_SEED_CELLS) {\n"
        "            fatal(\"Stage23 QA cleanup drop count mismatch\");\n"
        "        }\n"
        "        stage23_test_report_final();\n"
        "#endif\n\n"
        "        r = 0;\n"
    )
    false_c = replace_once(false_c, old_after_empty, new_after_empty, "false.c final check")
    patched["src/false.c"] = false_c

    qa_src = E / "runtime_qa_src"
    qa_src.mkdir(parents=True, exist_ok=False)
    shutil.copy2(UPSTREAM_SRC / "interpreter.c", qa_src / "interpreter.c")
    shutil.copy2(UPSTREAM_SRC / "false.h", qa_src / "false.h")
    shutil.copytree(UPSTREAM_SRC / "src", qa_src / "src")
    shutil.copytree(UPSTREAM_SRC / "utils", qa_src / "utils")
    for name, content in patched.items():
        target = qa_src / name
        target.write_text(content, encoding="utf-8")

    diff_parts = []
    for name in ("src/stack.h", "src/stack.c", "src/false.c"):
        diff_parts.extend(difflib.unified_diff(
            original[name].splitlines(keepends=True),
            patched[name].splitlines(keepends=True),
            fromfile="pinned/" + name,
            tofile="qa-only/" + name,
        ))
    patch_text = "".join(diff_parts)
    (E / "runtime_qa_patch.diff").write_text(patch_text, encoding="utf-8")
    patch_hashes = {
        "original_runtime_sources": {name: sha(value.encode("utf-8")) for name, value in original.items()},
        "patched_runtime_sources": {name: sha(value.encode("utf-8")) for name, value in patched.items()},
        "runtime_qa_patch_sha256": sha(patch_text.encode("utf-8")),
    }
    return qa_src, patch_hashes


def compile_runtime(source_root, output, seed_count, evidence_prefix):
    command = [
        "gcc", "-Wall", "-Wextra", "-O3", "-D_GNU_SOURCE",
        "-DSTAGE23_CLEANUP_QA",
        f"-DSTAGE23_QA_SEED_CELLS={seed_count}",
        f"-I{source_root}", f"-I{source_root / 'src'}",
        str(source_root / "interpreter.c"),
        str(source_root / "src" / "false.c"),
        str(source_root / "utils" / "file.c"),
        str(source_root / "src" / "stack.c"),
        str(source_root / "src" / "slice.c"),
        str(source_root / "src" / "storage.c"),
        str(source_root / "src" / "token.c"),
        "-o", str(output),
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=180, check=False)
    (E / (evidence_prefix + "_compiler.stdout")).write_text(result.stdout, encoding="utf-8")
    (E / (evidence_prefix + "_compiler.stderr")).write_text(result.stderr, encoding="utf-8")
    if result.returncode != 0:
        raise RuntimeError("QA runtime compilation failed: " + result.stderr[-4000:])
    assert output.is_file() and os.access(output, os.X_OK)
    return sha(output.read_bytes()), command


def compile_original_runtime():
    output = E / "runtime_build" / "false_int_original"
    output.parent.mkdir(parents=True, exist_ok=True)
    command = [
        "gcc", "-Wall", "-Wextra", "-O3", "-D_GNU_SOURCE",
        f"-I{UPSTREAM_SRC}", f"-I{UPSTREAM_SRC / 'src'}",
        str(UPSTREAM_SRC / "interpreter.c"),
        str(UPSTREAM_SRC / "src" / "false.c"),
        str(UPSTREAM_SRC / "utils" / "file.c"),
        str(UPSTREAM_SRC / "src" / "stack.c"),
        str(UPSTREAM_SRC / "src" / "slice.c"),
        str(UPSTREAM_SRC / "src" / "storage.c"),
        str(UPSTREAM_SRC / "src" / "token.c"),
        "-o", str(output),
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=180, check=False)
    (E / "original_runtime_compiler.stdout").write_text(result.stdout, encoding="utf-8")
    (E / "original_runtime_compiler.stderr").write_text(result.stderr, encoding="utf-8")
    if result.returncode != 0:
        raise RuntimeError("Original pinned runtime compilation failed: " + result.stderr[-4000:])
    return sha(output.read_bytes()), command


def limits():
    resource.setrlimit(resource.RLIMIT_AS, (LIMIT, LIMIT))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


CLEANUP_PROGRAM = (
    '"S23_CLEANUP_BEGIN;"B\n'
    + CLEANUP_LOOP + "\n"
    + 'z;0=~["S23_Z_NOT_ZERO"0 0/]?\n'
    + '"S23_CLEANUP_END;"B\n'
)
EXPECTED_STDOUT = b"S23_CLEANUP_BEGIN;S23_CLEANUP_END;"


def run_control(binary, program_path):
    command = ["stdbuf", "-o0", str(binary), "-e", str(program_path)]
    result = subprocess.run(
        command, capture_output=True, timeout=15, preexec_fn=limits, check=False
    )
    stdout = result.stdout
    stderr = result.stderr
    lines = stderr.decode("utf-8", errors="replace").splitlines()
    expected_lines = [
        "S23_CLEANUP_SEED cells=3 token_size=24 bytes=72",
        "S23_CLEANUP_PROGRESS drops=3 remaining=0",
        "S23_CLEANUP_NATIVE_FINAL drops=3 expected=3 depth=0",
    ]
    passed = result.returncode == 0 and stdout == EXPECTED_STDOUT and lines == expected_lines
    report = {
        "seed_cells": 3,
        "exit_code": result.returncode,
        "stdout": stdout.decode("ascii", errors="replace"),
        "stdout_sha256": sha(stdout),
        "stderr_lines": lines,
        "passed": passed,
    }
    (E / "control.stdout").write_bytes(stdout)
    (E / "control.stderr").write_bytes(stderr)
    dump(E / "control.json", report)
    assert passed, report
    return report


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


def run_native(binary, program_path):
    started = time.monotonic()
    deadline = started + TIMEOUT
    output = bytearray()
    errors = bytearray()
    stdout_markers = (
        b"S23_CLEANUP_BEGIN;",
        b"S23_CLEANUP_END;",
    )
    marker_events = {}
    progress_events = []
    stderr_pending = bytearray()
    samples = []
    timed_out = False
    pipe_drain_timeout = False
    exit_elapsed = None
    next_sample = started
    selector = selectors.DefaultSelector()

    command = ["stdbuf", "-o0", str(binary), "-e", str(program_path)]
    with (E / "stdout.bin").open("wb") as stdout_file, \
         (E / "stderr.bin").open("wb") as stderr_file, \
         (E / "samples.jsonl").open("w", encoding="utf-8") as samples_file, \
         (E / "progress.jsonl").open("w", encoding="utf-8") as progress_file:
        with subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0,
            start_new_session=True,
            preexec_fn=limits,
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
                        for marker in stdout_markers:
                            if marker not in marker_events and marker in output:
                                event = {
                                    "marker": marker.decode("ascii"),
                                    "observed_seconds": round(elapsed, 6),
                                    "process_alive_at_observation": process.poll() is None,
                                    "stdout_bytes_observed": len(output),
                                }
                                marker_events[marker] = event
                    else:
                        errors.extend(chunk)
                        stderr_file.write(chunk)
                        stderr_file.flush()
                        stderr_pending.extend(chunk)
                        while b"\n" in stderr_pending:
                            raw_line, _, remainder = stderr_pending.partition(b"\n")
                            stderr_pending = bytearray(remainder)
                            line = raw_line.decode("utf-8", errors="replace")
                            if line.startswith("S23_CLEANUP_PROGRESS "):
                                match = re.fullmatch(
                                    r"S23_CLEANUP_PROGRESS drops=(\d+) remaining=(\d+)", line
                                )
                                event = {
                                    "line": line,
                                    "observed_seconds": round(time.monotonic() - started, 6),
                                    "process_alive_at_observation": process.poll() is None,
                                }
                                if match:
                                    event["drops"] = int(match.group(1))
                                    event["remaining"] = int(match.group(2))
                                progress_events.append(event)
                                progress_file.write(json.dumps(event, sort_keys=True) + "\n")
                                progress_file.flush()

                now = time.monotonic()
                if process.poll() is None and now >= next_sample:
                    sample = {
                        "elapsed_seconds": round(now - started, 6),
                        **proc_snapshot(process.pid),
                        "stdout_bytes_observed": len(output),
                        "stderr_bytes_observed": len(errors),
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
    stderr_lines = stderr.decode("utf-8", errors="replace").splitlines()
    expected_counts = list(range(PROGRESS_STEP, EXPECTED_HEAP_CELLS, PROGRESS_STEP))
    expected_counts.append(EXPECTED_HEAP_CELLS)
    expected_progress_lines = [
        f"S23_CLEANUP_PROGRESS drops={count} remaining={EXPECTED_HEAP_CELLS - count}"
        for count in expected_counts
    ]
    expected_stderr_lines = [
        f"S23_CLEANUP_SEED cells={EXPECTED_HEAP_CELLS} "
        f"token_size={EXPECTED_TOKEN_SIZE} "
        f"bytes={EXPECTED_HEAP_CELLS * EXPECTED_TOKEN_SIZE}",
        *expected_progress_lines,
        f"S23_CLEANUP_NATIVE_FINAL drops={EXPECTED_HEAP_CELLS} "
        f"expected={EXPECTED_HEAP_CELLS} depth=0",
    ]
    positions = {marker.decode("ascii"): stdout.find(marker) for marker in stdout_markers}
    ordered = all(position >= 0 for position in positions.values()) and (
        list(positions.values()) == sorted(positions.values())
    )
    rss_values = [sample["rss_kib"] for sample in samples if sample["rss_kib"] is not None]
    vm_values = [sample["vm_kib"] for sample in samples if sample["vm_kib"] is not None]
    peak_rss = max(rss_values, default=0)
    peak_vm = max(vm_values, default=0)
    cleanup_begin = marker_events.get(stdout_markers[0])
    cleanup_end = marker_events.get(stdout_markers[1])
    cleanup_elapsed = (
        round(cleanup_end["observed_seconds"] - cleanup_begin["observed_seconds"], 6)
        if cleanup_begin and cleanup_end else None
    )
    progress_exact = [event.get("line") for event in progress_events] == expected_progress_lines
    resource_ok = (
        0 < peak_rss <= LIMIT // 1024
        and 0 < peak_vm <= LIMIT // 1024
        and 0 < exit_elapsed <= TIMEOUT
    )
    passed = (
        code == 0
        and not timed_out
        and not pipe_drain_timeout
        and stdout == EXPECTED_STDOUT
        and stderr_lines == expected_stderr_lines
        and ordered
        and progress_exact
        and len(progress_events) == len(expected_counts)
        and resource_ok
        and cleanup_elapsed is not None
    )
    return {
        "native_executed": True,
        "probe_pass": passed,
        "exit_code": code,
        "timed_out": timed_out,
        "elapsed_seconds": round(exit_elapsed, 6),
        "timeout_seconds": TIMEOUT,
        "address_space_limit_bytes": LIMIT,
        "stdout": stdout.decode("ascii", errors="replace"),
        "stdout_sha256": sha(stdout),
        "stderr_sha256": sha(stderr),
        "stderr_lines": stderr_lines,
        "expected_stderr_lines": expected_stderr_lines,
        "stdout_marker_positions_bytes": positions,
        "stdout_markers_ordered": ordered,
        "progress_events": progress_events,
        "progress_exact": progress_exact,
        "cleanup_elapsed_seconds": cleanup_elapsed,
        "sample_count": len(samples),
        "peak_sampled_rss_kib": peak_rss,
        "peak_sampled_vm_kib": peak_vm,
        "pipe_drain_timeout": pipe_drain_timeout,
        "process_final_stack_empty": code == 0 and any(
            line == f"S23_CLEANUP_NATIVE_FINAL drops={EXPECTED_HEAP_CELLS} "
                    f"expected={EXPECTED_HEAP_CELLS} depth=0"
            for line in stderr_lines
        ),
        "progress_interval_drops": PROGRESS_STEP,
        "expected_drop_count": EXPECTED_HEAP_CELLS,
    }


def main():
    E.mkdir(parents=True, exist_ok=False)
    head = verify_environment()
    qa_hashes = archive_qa_source(head)
    reconstruction = reconstruct_exact_original()

    runtime_source_hashes = {
        name: sha((UPSTREAM_SRC / name).read_bytes())
        for name in (
            "interpreter.c", "false.h", "src/false.c", "src/stack.c",
            "src/stack.h", "src/slice.c", "src/storage.c", "src/token.c",
            "utils/file.c",
        )
    }
    runtime_text = {
        name: (UPSTREAM_SRC / name).read_text(encoding="utf-8")
        for name in ("src/false.c", "src/stack.c", "src/stack.h", "interpreter.c")
    }
    assert "case '%':\n            stack_drop();" in runtime_text["src/false.c"]
    assert "case '#':\n                {\n                    struct slice body = stack_pop_lambda();" in runtime_text["src/false.c"]
    assert 'void stack_drop(void)\n{\n    pop();\n    slog("drop", NULL);\n}' in runtime_text["src/stack.c"]
    assert "if (!stack_.log) {\n        free(rhs);\n        return;\n    }" in runtime_text["src/stack.c"]
    assert "config.log_stack   = NULL;" in runtime_text["interpreter.c"]
    assert "stack_init(fatal, g_.config.log_stack ? log_stack_operation : NULL);" in runtime_text["src/false.c"]
    assert "enum tok {\n    tokNumber,\n    tokVariable,\n    tokLambda\n};" in (UPSTREAM_SRC / "src" / "token.h").read_text(encoding="utf-8")

    proof = {
        "runtime_semantics": {
            "percent_dispatch": "% calls stack_drop() exactly once",
            "stack_drop": "pop() decrements stack_.depth and its returned token is discarded",
            "logging": "the pinned interpreter sets log_stack=NULL; slog returns without inspecting token payload",
            "loop": "the pinned # operator repeatedly executes condition then body until condition is false",
            "body": CLEANUP_LOOP,
            "body_effect": "one stack_drop plus z := z - 1 per iteration",
            "token_payload": "zero-initialized tokNumber(0); payload is not observed by stack_drop/slog in this configuration",
        },
        "state_equivalence": {
            "stack_depth_at_cleanup_entry": EXPECTED_HEAP_CELLS,
            "z_register_at_cleanup_entry": EXPECTED_HEAP_CELLS,
            "token_size_bytes": EXPECTED_TOKEN_SIZE,
            "stack_array_bytes": EXPECTED_HEAP_CELLS * EXPECTED_TOKEN_SIZE,
            "contiguous_token_array": True,
            "same_pinned_interpreter_loop": True,
            "same_stack_drop_implementation_except_QA_counter_and_progress_output": True,
            "original_full_pair_reexecuted": False,
            "prior_exact_full_fixture_success_proves_empty_stack_after_N_drops": True,
        },
    }
    (E / "cleanup_only_program.false").write_text(CLEANUP_PROGRAM, encoding="utf-8")
    prepared = {
        "project_id": PROJECT,
        "status": "PREPARED_NOT_EXECUTED",
        "workflow_head": head,
        "branch": "FALSE+العربية",
        "source_lock": SOURCE,
        "runtime_pin": RUNTIME,
        "runtime_source_sha256": runtime_source_hashes,
        "qa_source_sha256": qa_hashes,
        "reconstruction": reconstruction,
        "baseline": BASELINE,
        "state_equivalence_proof": proof,
        "expected_stdout": EXPECTED_STDOUT.decode("ascii"),
        "expected_heap_cells": EXPECTED_HEAP_CELLS,
        "expected_stack_bytes": EXPECTED_HEAP_CELLS * EXPECTED_TOKEN_SIZE,
        "timeout_seconds": TIMEOUT,
        "address_space_limit_bytes": LIMIT,
        "native_executed": False,
        "probe_pass": False,
        "stage_acceptance": False,
        "production_source_modified": False,
        "production_runtime_modified": False,
        "full_pair_rerun": False,
        "merge_or_release": False,
    }
    dump(E / "prepared.json", prepared)
    dump(E / "receipt.json", prepared)

    original_runtime_sha, original_command = compile_original_runtime()
    qa_src, patch_hashes = patch_runtime_sources()
    control_binary = E / "runtime_build" / "false_cleanup_control"
    probe_binary = E / "runtime_build" / "false_cleanup_probe"
    control_sha, control_command = compile_runtime(qa_src, control_binary, 3, "control")
    probe_sha, probe_command = compile_runtime(
        qa_src, probe_binary, EXPECTED_HEAP_CELLS, "cleanup_probe"
    )
    (E / "runtime_build" / "original_runtime.sha256").write_text(
        original_runtime_sha + "\n", encoding="ascii"
    )
    (E / "runtime_build" / "control_runtime.sha256").write_text(
        control_sha + "\n", encoding="ascii"
    )
    (E / "runtime_build" / "cleanup_probe_runtime.sha256").write_text(
        probe_sha + "\n", encoding="ascii"
    )

    control = run_control(control_binary, E / "cleanup_only_program.false")
    prepared.update(
        status="CONTROL_PASS_READY_FOR_NATIVE",
        original_runtime_binary_sha256=original_runtime_sha,
        control_runtime_binary_sha256=control_sha,
        cleanup_probe_runtime_binary_sha256=probe_sha,
        runtime_qa_patch_sha256=patch_hashes["runtime_qa_patch_sha256"],
        runtime_qa_source_hashes=patch_hashes,
        control=control,
        compiler_version=subprocess.check_output(["gcc", "--version"], text=True).splitlines()[0],
        original_compile_command=original_command,
        control_compile_command=control_command,
        cleanup_probe_compile_command=probe_command,
    )
    dump(E / "prepared.json", prepared)
    dump(E / "receipt.json", prepared)

    result = run_native(probe_binary, E / "cleanup_only_program.false")
    prepared.update(result)
    prepared.update(
        status="COMPLETED" if result["probe_pass"] else "COMPLETED_NOT_ACCEPTED",
        native_executed=True,
        probe_pass=result["probe_pass"],
        stage_acceptance=False,
        production_source_modified=False,
        production_runtime_modified=False,
        full_pair_rerun=False,
        retained_heap_double_full_assessed=False,
        merge_or_release=False,
    )
    dump(E / "receipt.json", prepared)
    print(json.dumps(prepared, sort_keys=True))
    if not result["probe_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
