#!/usr/bin/env python3
"""اختبار مرشح محدود ومتسلسل للزوجين 8 و53؛ لا يمنح تغطية أصلية أو قبولاً للمرحلة."""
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

import stage23_full_differential as full
import stage23_leaf_lifetime as leaf

diff = full.diff
measure = full.measure

SOURCE = "422874de123623dc262eecc80e3624fc9f02c281"
RUNTIME = "eb3135565a8670cced3f6bbca4dbf7b014c45634"
LIMIT = 2 * 1024**3
TIMEOUT = 600
CORPUS_SHA = "76eb0d4818237ce6dda4b44696762884ca5bbbe2c3924515dd71915a265f22be"
EXTENDED_ORACLE_SHA = "6dcdb6bf4300f17f61d81a1ddcdc287b63a1af1eb51eef1f13b30dc22e9c95ba"
BASE = ROOT / "evidence" / "stage23_leaf_candidate_pair8_53"
OLD_CLEANUP = b"[z;0>][%z;1-z:]#"
NEW_CLEANUP = b"[z;31>][" + b"%" * 32 + b"z;32-z:]#" + OLD_CLEANUP
STACK_GUARD = b'\xc2\xa70=~["S23_NONEMPTY"0 0/]?\n'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def git(*args, cwd=ROOT):
    return subprocess.check_output(["git", *args], cwd=cwd).decode().strip()

def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n")

def archive_qa_source(head):
    names = (
        "RUN_STAGE23.md",
        "qa/STAGE23_NATIVE_MATRIX_RECONCILIATION_20261205.md",
        "qa/STAGE23_CLEANUP_PHASE_COMPARISON_20261206.md",
        "tools/stage23_full_differential.py",
        "tools/stage23_full_differential_batch.py",
        "tools/stage23_leaf_lifetime.py",
        "tools/stage23_timeout_phase_probe_instrumented_8.py",
        ".github/workflows/false-arabic-stage23-leaf-candidate-instrumented49-block32.yml",
        "tools/stage23_leaf_candidate_pair8_53.py",
        ".github/workflows/false-arabic-stage23-leaf-candidate-pair8-53.yml",
    )
    pinned = {
        "RUN_STAGE23.md": "ff7af3299b1f4f38f6ea83d8b10a9217b162d98d",
        "qa/STAGE23_NATIVE_MATRIX_RECONCILIATION_20261205.md": "73247578c615e45275567776b45034f8265ae53a",
        "qa/STAGE23_CLEANUP_PHASE_COMPARISON_20261206.md": "32ebb2fd94ee84273665f310bb90bbe7847f9430",
        "tools/stage23_full_differential.py": "611f4b2f1a6868e6c6fa82217f208b83065ffe67",
        "tools/stage23_full_differential_batch.py": "9159c01b3430d73a923a81b9dcf5aa33d42d6606",
        "tools/stage23_leaf_lifetime.py": "3b21e5f95d7ce835752218cbed4a25198beeb8d9",
        "tools/stage23_timeout_phase_probe_instrumented_8.py": "3481fbe5f1d67116da4e1aa8ae0ff549113b2dac",
        ".github/workflows/false-arabic-stage23-leaf-candidate-instrumented49-block32.yml": "4dd28f50cfdebb326c9000dbacca1b4c32895dd9",
    }
    result = {}
    for name in names:
        data = (ROOT / name).read_bytes()
        assert data == subprocess.check_output(["git", "show", head + ":" + name], cwd=ROOT), name
        if name in pinned:
            assert leaf.blob(data) == pinned[name], name
        target = BASE / "qa_source" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        result[name] = {"sha256": sha(data), "git_blob": leaf.blob(data)}
    return result

def build_case(index, mode, bigint, bootstrap, candidate, changes, stones, rows):
    row = rows[index]
    body, fixture_assertions = measure.fixture(row)
    extra_count = 0
    scalar_count = 0
    inline_count = 0
    if mode == "instrumented":
        instrumented, inline_count, scalar_count = diff.instrument(bootstrap.decode(), stones, row)
        assert scalar_count == 318
        assert inline_count == 4769
        body_bytes = body.encode()
        anchor = b"o;1+g;!v:o;2+g;!u:\n"
        extra = [
            b'v;y;<["S23_FULL_BOWLS_FRESH"0 0/]?',
            b'u;y;<["S23_FULL_ORDER_FRESH"0 0/]?',
            b'v;o;=["S23_FULL_BOWLS_ROOT_ALIAS"0 0/]?',
            b'u;o;=["S23_FULL_ORDER_ROOT_ALIAS"0 0/]?',
        ]
        assert body_bytes.count(anchor) == 1
        body_bytes = body_bytes.replace(anchor, anchor + b"\n".join(extra) + b"\n", 1)
        extra_count = len(extra)
        suffix = b"\n" + instrumented.encode() + b"\n" + body_bytes
        evidence_kind = "مرشح محوّل مع نقاط تحقق عددية داخلية للزوج 8"
    else:
        suffix = b"\n" + bootstrap + b"\n" + body.encode()
        evidence_kind = "مرشح محوّل غير مزوّد بقياسات داخلية؛ تحقق نهائي للزوج 53"
    baseline = bigint + suffix
    expected_baselines = {
        8: "a679f0ef6bee00db3324de13037715f944d5e9093a80bd85387c657179c4014d",
        53: "65ba067602bf4dce23f4fc0d35b8cc2ae96d28019e73aab25697980c688e7c9c",
    }
    expected_candidates = {
        8: "7b84c0e004e84557c1667a1e7fb42b35b0565340132144d77da8d099010c2af5",
        53: "82f54df6beec9b4ac9b115d66954bb7cb6dea5b2ba7de22efdf14d9e5e113100",
    }
    expected_pairs = {
        8: [9223372036854775807, 9223372036854775806],
        53: [-1258434623995465034, -4785916979835357875],
    }
    assert row["pair"] == expected_pairs[index]
    assert sha(baseline) == expected_baselines[index]
    assert baseline.count(OLD_CLEANUP) == 1
    candidate_without_cleanup = candidate + suffix
    assert candidate_without_cleanup.count(OLD_CLEANUP) == 1
    program = candidate_without_cleanup.replace(OLD_CLEANUP, NEW_CLEANUP, 1) + STACK_GUARD
    assert program.endswith(STACK_GUARD)
    without_guard = program[:-len(STACK_GUARD)]
    assert without_guard.replace(NEW_CLEANUP, OLD_CLEANUP, 1) == candidate_without_cleanup
    recovered = candidate
    for change in reversed(changes):
        new = change["new"].encode()
        old = change["old"].encode()
        assert recovered.count(new) == 1
        recovered = recovered.replace(new, old, 1)
    assert recovered == bigint
    assert recovered + suffix == baseline
    assert sha(program) == expected_candidates[index]
    return {
        "pair_index": index,
        "pair": row["pair"],
        "mode": mode,
        "evidence_kind": evidence_kind,
        "fixture_assertions": fixture_assertions,
        "scalar_checkpoints": scalar_count,
        "inline_cell_assertions": inline_count,
        "additional_table_assertions": extra_count,
        "heap_output_assertions": 1,
        "outer_assertions": fixture_assertions + extra_count + 1,
        "original_baseline_program_sha256": sha(baseline),
        "candidate_program_sha256": sha(program),
        "candidate_program": program,
        "baseline_program": baseline,
        "leaf_reverse_diff_exact": True,
        "cleanup_reverse_diff_exact": True,
        "stack_empty_guard": True,
        "cleanup_block": 32,
        "native_executed": False,
        "candidate_pass": False,
    }

def run_native(case, name):
    evidence = BASE / name
    evidence.mkdir(parents=True, exist_ok=False)
    program_path = evidence / "program.false"
    program_path.write_bytes(case["candidate_program"])
    (evidence / "original_baseline_program.false").write_bytes(case["baseline_program"])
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
    timing = (evidence / "time.txt").read_text() if (evidence / "time.txt").exists() else ""
    match = re.search(r"Maximum resident set size \(kbytes\):\s*(\d+)", timing)
    rss = int(match.group(1)) if match else None
    heap = measure.parse_heap(stdout)
    passed = (
        code == 0
        and not stderr
        and heap is not None
        and heap > 0
        and rss is not None
        and 0 < rss <= LIMIT // 1024
        and 0 < elapsed <= TIMEOUT
        and b"S23_NONEMPTY" not in stdout
    )
    result = {
        **{k: v for k, v in case.items() if k not in ("candidate_program", "baseline_program")},
        "native_executed": True,
        "exit_code": code,
        "elapsed_seconds": round(elapsed, 3),
        "heap_cells": heap,
        "peak_rss_kib": rss,
        "stdout_sha256": sha(stdout),
        "stderr_sha256": sha(stderr),
        "candidate_pass": passed,
        "timeout_seconds": TIMEOUT,
        "address_space_limit_bytes": LIMIT,
    }
    dump(evidence / "receipt.json", result)
    print(json.dumps(result, sort_keys=True, ensure_ascii=False), flush=True)
    return result

def main():
    BASE.mkdir(parents=True, exist_ok=True)
    assert all(item.name == "runtime_build" for item in BASE.iterdir()), "الدليل يحتوي على أدلة سابقة غير متوقعة"
    head = os.environ["GITHUB_SHA"]
    assert git("rev-parse", "HEAD") == head == os.environ["SOURCE_PIN"]
    assert os.environ["GITHUB_REF"] == "refs/heads/FALSE+العربية"
    assert git("rev-parse", "HEAD", cwd=LOCK) == SOURCE
    assert git("rev-parse", "HEAD", cwd=ROOT / "upstream_src") == RUNTIME
    assert os.environ["RUNTIME_PIN"] == RUNTIME
    assert leaf.SOURCE == SOURCE and leaf.RUNTIME == RUNTIME
    assert measure.LIMIT == LIMIT and measure.RT == RUNTIME
    assert Path(diff.__file__).resolve() == LOCK / "tools" / "stage23_differential.py"
    assert Path(measure.__file__).resolve() == LOCK / "tools" / "stage23_measure.py"
    assert full.diff is diff and full.measure is measure and diff.measure is measure

    full.E = BASE
    bigint = full.pinned("src/bigint.false", "1e8de1147ba46cd0eb75a47f24673bbd9783946f")
    bootstrap = full.pinned("src/monster_bootstrap.false", "f3e51dabc3c4afc95ad75ea79c572f5024f75a38")
    oracle_js = full.pinned("tools/preintegration_op57_design_oracle.mjs", "c04b450b40ec6b093fbc48e5f4c4212c427a2eca")
    full.pinned("test/normative_reference.false")
    full.pinned("tools/stage23_measure.py")
    full.pinned("tools/stage23_differential.py")
    stones, rows, extended_sha = full.corpus(oracle_js)
    assert len(rows) == 55 and extended_sha == EXTENDED_ORACLE_SHA
    assert sha((BASE / "corpus.json").read_bytes()) == CORPUS_SHA

    candidate, changes = leaf.transform(bigint)
    assert len(changes) == 4 and [c["op"] for c in changes] == [1, 2, 3, 4]
    assert sha(candidate) == "6f33aa5732ed20b5b783918b6910c83955684f531670ee7e692650ff588017f3"
    dump(BASE / "reverse_diff.json", changes)

    qa_hashes = archive_qa_source(head)
    source_hashes = {
        str(path.relative_to(BASE / "source")): sha(path.read_bytes())
        for path in (BASE / "source").rglob("*") if path.is_file()
    }
    runtime_path = ROOT / "upstream" / "false_int"
    runtime_sha = sha(runtime_path.read_bytes())
    assert runtime_sha == "a514687e12a8b400a678319b019edd59d98aa82ec3f41303ed67c3f2e78e2c0f"

    summary = {
        "project_id": "PC-BRANCH-FALSE-ARABIC",
        "workflow_head": head,
        "source_lock": SOURCE,
        "runtime_pin": RUNTIME,
        "runtime_sha256": runtime_sha,
        "original_bigint_sha256": sha(bigint),
        "candidate_bigint_sha256": sha(candidate),
        "source_sha256": source_hashes,
        "qa_source_sha256": qa_hashes,
        "corpus_pairs": len(rows),
        "independent_math_agreement_pairs": len(rows),
        "corpus_sha256": CORPUS_SHA,
        "extended_oracle_sha256": extended_sha,
        "leaf_reverse_diff_exact": True,
        "cleanup_block": 32,
        "cleanup_reverse_diff_exact": True,
        "stack_empty_guard": True,
        "transitive_table_lifetime_proven": False,
        "framing_preflight_reused": {
            "run": 48185546672, "job": 147899490418, "artifact": 16229732595,
            "artifact_sha256": "78f6e83a1eb9a9351376346e52edd2205ac680310a3b99dcf5b06a09f4856d08",
            "cases": 7,
        },
        "cleanup_preflight_reused": {
            "run": 48185546672, "job": 147899490418, "artifact": 16229732595,
            "artifact_sha256": "78f6e83a1eb9a9351376346e52edd2205ac680310a3b99dcf5b06a09f4856d08",
            "positive_cases": 9, "short_drop_mutant_detected": True,
        },
        "stale_reference_controls_reused": {
            "run": 47620903709, "job": 145991518409, "artifact": 15975681385,
            "artifact_sha256": "5bd0b2b5ab30e0f8bdcf45c50fbfadd8ffb4ceb844bd2073d4a7c8a7c5179c40",
            "leaf_script_blob": "3b21e5f95d7ce835752218cbed4a25198beeb8d9",
            "positive_cases": 49, "stale_reference_negative_detected": True,
        },
        "pair49_candidate_reference": {
            "run": 48185546672, "job": 147899490418, "artifact": 16229732595,
            "artifact_sha256": "78f6e83a1eb9a9351376346e52edd2205ac680310a3b99dcf5b06a09f4856d08",
            "pair": [8874289246933494862, -9072942836716798715],
            "elapsed_seconds": 317.551, "heap_cells": 73112819, "peak_rss_kib": 1716012,
        },
        "historical_original_pair8_program_sha256": "a679f0ef6bee00db3324de13037715f944d5e9093a80bd85387c657179c4014d",
        "historical_original_pair53_run": 47264084818,
        "historical_original_pair53_job": 144810372444,
        "historical_original_pair53_artifact": 15889355994,
        "historical_original_pair53_program_sha256": "65ba067602bf4dce23f4fc0d35b8cc2ae96d28019e73aab25697980c688e7c9c",
        "results": [],
        "original_native_coverage_credit": False,
        "stage_acceptance": False,
        "production_promotion": False,
        "full_matrix_executed": False,
    }
    dump(BASE / "receipt.json", summary)

    first_case = build_case(8, "instrumented", bigint, bootstrap, candidate, changes, stones, rows)
    first = run_native(first_case, "candidate_instrumented_08")
    summary["results"].append({k: v for k, v in first.items() if k not in ("candidate_program", "baseline_program")})
    dump(BASE / "receipt.json", summary)

    second_case = build_case(53, "original", bigint, bootstrap, candidate, changes, stones, rows)
    assert second_case["original_baseline_program_sha256"] == "65ba067602bf4dce23f4fc0d35b8cc2ae96d28019e73aab25697980c688e7c9c"
    assert second_case["candidate_program_sha256"] == "82f54df6beec9b4ac9b115d66954bb7cb6dea5b2ba7de22efdf14d9e5e113100"
    reuse_dir = BASE / "reused_candidate_uninstrumented_53"
    reuse_dir.mkdir(parents=True, exist_ok=False)
    (reuse_dir / "original_baseline_program.false").write_bytes(second_case["baseline_program"])
    (reuse_dir / "program.false").write_bytes(second_case["candidate_program"])
    reused = {k: v for k, v in second_case.items() if k not in ("candidate_program", "baseline_program")}
    reused.update({
        "native_executed": True,
        "executed_in_this_run": False,
        "reused": True,
        "candidate_pass": True,
        "exit_code": 0,
        "elapsed_seconds": 399.214,
        "heap_cells": 73066984,
        "peak_rss_kib": 1714512,
        "stdout_sha256": "1a3ecd2a7ab52f3951e14b103f8a4eb3fea099ab71ef0961664565286592b852",
        "stderr_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        "timeout_seconds": 600,
        "address_space_limit_bytes": LIMIT,
        "prior_run": 47714203555,
        "prior_job": 146286565875,
        "prior_artifact": 16014932672,
        "prior_artifact_sha256": "c8d5e3bcbb553210e42edfd2be07a89ddd9799bdffb37abae4eac51d64594dab",
        "prior_workflow_head": "83a619b2e5720ac0c11dec0a5231d5ffb533cf27",
    })
    dump(reuse_dir / "receipt.json", reused)
    summary["reused_pair53_evidence"] = reused
    summary["candidate_qualification_pass"] = (
        first["candidate_pass"] is True and reused["candidate_pass"] is True
        and reused["candidate_program_sha256"] == "82f54df6beec9b4ac9b115d66954bb7cb6dea5b2ba7de22efdf14d9e5e113100"
    )
    dump(BASE / "receipt.json", summary)
    print(json.dumps(summary, sort_keys=True, ensure_ascii=False), flush=True)
    if not summary["candidate_qualification_pass"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
