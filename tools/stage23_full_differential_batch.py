#!/usr/bin/env python3
"""Run one frozen Stage23 corpus pair against the exact original locked FALSE source."""
# Reused exact prior coverage: instrumented pair 1 (run 46923471966), original pairs 1-8 (run 46078216080).
# The matrix contains only missing pair/mode cells; max-parallel=2 bounds Native concurrency.
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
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

SOURCE = "422874de123623dc262eecc80e3624fc9f02c281"
RUNTIME = "eb3135565a8670cced3f6bbca4dbf7b014c45634"
LIMIT = 2 * 1024**3
TIMEOUT = 600
CORPUS_SHA = "76eb0d4818237ce6dda4b44696762884ca5bbbe2c3924515dd71915a265f22be"
EXTENDED_ORACLE_SHA = "6dcdb6bf4300f17f61d81a1ddcdc287b63a1af1eb51eef1f13b30dc22e9c95ba"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args, cwd=ROOT):
    return subprocess.check_output(["git", *args], cwd=cwd).decode().strip()


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")


def archive_qa_source(evidence, head):
    names = (
        "RUN_STAGE23.md",
        "tools/stage23_full_differential.py",
        "tools/stage23_full_differential_batch.py",
        ".github/workflows/false-arabic-stage23-full-differential.yml",
    )
    result = {}
    for name in names:
        data = (ROOT / name).read_bytes()
        assert data == subprocess.check_output(["git", "show", head + ":" + name], cwd=ROOT), name
        target = evidence / "qa_source" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        result[name] = sha(data)
    return result


def run_native(program_path, evidence):
    measure.E = evidence
    measure.framing_preflight()
    started = time.monotonic()
    command = [
        "/usr/bin/time", "-v", "-o", str(evidence / "time.txt"),
        "upstream/false_int", "-e", str(program_path),
    ]
    with subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
        preexec_fn=measure.limits,
    ) as process:
        try:
            stdout, stderr = process.communicate(timeout=TIMEOUT)
            code = process.returncode
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            stdout, stderr = process.communicate()
            code = 124
    elapsed = time.monotonic() - started
    (evidence / "stdout.txt").write_bytes(stdout)
    (evidence / "stderr.txt").write_bytes(stderr)
    (evidence / "exit_code.txt").write_text(str(code) + "\n")
    heap = measure.parse_heap(stdout)
    timing = (evidence / "time.txt").read_text() if (evidence / "time.txt").exists() else ""
    match = re.search(r"Maximum resident set size \(kbytes\):\s*(\d+)", timing)
    rss = int(match.group(1)) if match else None
    passed = (
        code == 0
        and not stderr
        and heap is not None
        and heap > 0
        and rss is not None
        and 0 < rss <= LIMIT // 1024
        and 0 < elapsed <= TIMEOUT
    )
    return {
        "native_executed": True,
        "exit_code": code,
        "elapsed_seconds": round(elapsed, 3),
        "stdout_sha256": sha(stdout),
        "stderr_sha256": sha(stderr),
        "heap_cells": heap,
        "peak_rss_kib": rss,
        "probe_pass": passed,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pair-index", type=int, required=True)
    parser.add_argument("--mode", choices=("instrumented", "original"), required=True)
    args = parser.parse_args()

    index = args.pair_index
    mode = args.mode
    assert 0 <= index < 55
    evidence = ROOT / "evidence" / "stage23_full_differential_batch" / f"{mode}_{index:02d}"
    evidence.mkdir(parents=True, exist_ok=False)

    head = os.environ["SOURCE_PIN"]
    assert git("rev-parse", "HEAD") == head
    assert os.environ["GITHUB_SHA"] == head
    assert os.environ["GITHUB_REF"] == "refs/heads/FALSE+العربية"
    assert git("rev-parse", "HEAD", cwd=LOCK) == SOURCE
    assert git("rev-parse", "HEAD", cwd=ROOT / "upstream_src") == RUNTIME
    assert os.environ["RUNTIME_PIN"] == RUNTIME
    assert Path(full.__file__).resolve() == ROOT / "tools" / "stage23_full_differential.py"
    assert Path(diff.__file__).resolve() == LOCK / "tools" / "stage23_differential.py"
    assert Path(measure.__file__).resolve() == LOCK / "tools" / "stage23_measure.py"
    assert full.diff is diff and full.measure is measure and diff.measure is measure
    assert measure.LIMIT == LIMIT and measure.RT == RUNTIME

    full.E = evidence
    qa_hashes = archive_qa_source(evidence, head)

    bigint = full.pinned("src/bigint.false", "1e8de1147ba46cd0eb75a47f24673bbd9783946f")
    bootstrap = full.pinned("src/monster_bootstrap.false", "f3e51dabc3c4afc95ad75ea79c572f5024f75a38")
    js = full.pinned("tools/preintegration_op57_design_oracle.mjs", "c04b450b40ec6b093fbc48e5f4c4212c427a2eca")
    full.pinned("test/normative_reference.false")
    full.pinned("tools/stage23_measure.py")
    full.pinned("tools/stage23_differential.py")

    stones, rows, extended_sha = full.corpus(js)
    assert len(rows) == 55
    assert sha((evidence / "corpus.json").read_bytes()) == CORPUS_SHA
    assert extended_sha == EXTENDED_ORACLE_SHA
    row = rows[index]

    scalar_count = 0
    inline_assertions = 0
    additional_table_assertions = 0
    if mode == "instrumented":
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
        additional_table_assertions = len(extra)
        outer_assertions += len(extra)
        program = bigint + b"\n" + instrumented.encode() + b"\n" + body.encode()
        evidence_kind = "original_locked_op40_read_only_qa_checkpoint_instrumentation"
    else:
        body, outer_assertions = measure.fixture(row)
        program = bigint + b"\n" + bootstrap + b"\n" + body.encode()
        evidence_kind = "original_locked_op40_uninstrumented_final_output"

    program_path = evidence / "program.false"
    program_path.write_bytes(program)
    source_hashes = {
        str(path.relative_to(evidence / "source")): sha(path.read_bytes())
        for path in (evidence / "source").rglob("*")
        if path.is_file()
    }
    report = {
        "project_id": "PC-BRANCH-FALSE-ARABIC",
        "evidence_kind": evidence_kind,
        "mode": mode,
        "pair_index": index,
        "pair": row["pair"],
        "workflow_head": head,
        "source_lock": SOURCE,
        "runtime_pin": RUNTIME,
        "runtime_binary_sha256": sha((ROOT / "upstream" / "false_int").read_bytes()),
        "source_sha256": source_hashes,
        "qa_source_sha256": qa_hashes,
        "corpus_pairs": len(rows),
        "independent_math_agreement_pairs": len(rows),
        "corpus_sha256": CORPUS_SHA,
        "extended_oracle_sha256": extended_sha,
        "scalar_checkpoints": scalar_count,
        "inline_cell_assertions": inline_assertions,
        "outer_assertions": outer_assertions,
        "additional_table_assertions": additional_table_assertions,
        "program_sha256": sha(program),
        "original_locked_source": True,
        "production_source_modified": False,
        "qa_assertions_only": True,
        "native_executed": False,
        "probe_pass": False,
        "timeout_seconds": TIMEOUT,
        "address_space_limit_bytes": LIMIT,
        "stage_acceptance": False,
        "production_promotion": False,
        "github_run_id": os.environ.get("GITHUB_RUN_ID"),
        "github_run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
        "github_job": os.environ.get("GITHUB_JOB"),
    }
    dump(evidence / "receipt.json", report)

    report.update(run_native(program_path, evidence))
    dump(evidence / "receipt.json", report)
    print(json.dumps(report, sort_keys=True))
    if not report["probe_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
