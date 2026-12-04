#!/usr/bin/env python3
"""Fresh REF-41 Python checks against immutable corrected-Ada receipts; no Ada run."""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import platform
import re
import resource
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "evidence"
REF_ROOT = ROOT / "ref41"
MANIFEST_PATH = ROOT / "qa/issue29/v208_ref41_nine_compare.json"
BRANCH = "qa/issue29-ref41-nine-crosscheck-v208"
BASE = "bb7804974a58321c01a78fd4036019361231aa82"
PARENT = "a1a9ff4bc1b7507ff783a66061c0e23c89487cff"
MESSAGE = "fix(issue29-v208): parse diagnostic-prefixed receipt lines before fresh Python calls"
EXPECTED_PATHS = {
    ".github/workflows/issue29-v208-ref41-nine-comparison.yml",
    "qa/issue29/v208_ref41_nine_compare.py",
    "qa/issue29/v208_ref41_nine_compare.json",
}

def need(condition, message):
    if not condition:
        raise RuntimeError(message)

def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()

def sha_file(path):
    return sha_bytes(path.read_bytes())

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, stderr=subprocess.DEVNULL).decode().strip()

def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")

def load_manifest():
    m = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    need(m.get("schema") == "ISSUE29_REF41_NINE_FRESH_PYTHON_COMPARISONS/1", "manifest schema mismatch")
    need(len(m.get("cases", [])) == 9, "manifest must contain exactly nine pairs")
    need(len({(x["c"], x["t"]) for x in m["cases"]}) == 9, "duplicate input pair")
    need(all(len(x["corrected_ada_fields"]) == 5 for x in m["cases"]), "invalid five-field tuple")
    return m

def preflight():
    m = load_manifest()
    need(os.environ.get("GITHUB_ACTIONS") == "true", "CI only")
    need(os.environ.get("GITHUB_EVENT_NAME") == "push" and os.environ.get("GITHUB_RUN_ATTEMPT") == "1", "one push attempt only")
    need(os.environ.get("GITHUB_REF") == "refs/heads/" + BRANCH, "branch mismatch")
    need(git("rev-parse", "HEAD") == os.environ.get("GITHUB_SHA"), "HEAD/GITHUB_SHA mismatch")
    need(git("rev-parse", "HEAD^") == PARENT, "wrong harness-fix parent")
    need(git("rev-parse", "HEAD~2") == BASE, "wrong corrected-Ada base")
    need(git("rev-list", "--count", BASE + "..HEAD") == "2", "unexpected commit count")
    need(git("merge-base", BASE, "HEAD") == BASE, "wrong source ancestor")
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    need(event.get("head_commit", {}).get("message") == MESSAGE, "activation commit message mismatch")
    changed = set(git("diff", "--name-only", BASE + "...HEAD").splitlines())
    need(changed == EXPECTED_PATHS, "unexpected QA change set: " + repr(sorted(changed)))
    need(not git("diff", "--name-only", BASE, "HEAD", "--", "src"), "production src changed")
    for path, expected_blob in m["corrected_ada_source_pins"].items():
        need(git("rev-parse", "HEAD:" + path) == expected_blob, "corrected Ada source pin mismatch: " + path)
    lock = (ROOT / ".github/workflows/canonical-names-lock.yml").read_text(encoding="utf-8")
    need(lock.count("    if: " + "$" + "{{ false }}") == 42, "native dispatch hard-skip inventory changed")
    ref_commit = m["reference"]["commit"]
    need(subprocess.check_output(["git", "-C", str(REF_ROOT), "rev-parse", "HEAD"], stderr=subprocess.DEVNULL).decode().strip() == ref_commit, "REF-41 checkout SHA mismatch")
    ref_path = REF_ROOT / m["reference"]["path"]
    ref_raw = ref_path.read_bytes()
    need(subprocess.check_output(["git", "-C", str(REF_ROOT), "rev-parse", "HEAD:" + m["reference"]["path"]], stderr=subprocess.DEVNULL).decode().strip() == m["reference"]["git_blob"], "REF-41 Git blob mismatch")
    need(len(ref_raw) == m["reference"]["bytes"] and sha_bytes(ref_raw) == m["reference"]["sha256"], "REF-41 exact byte pin mismatch")
    write_json(EVIDENCE / "preflight.json", {
        "status": "PASS_SOURCE_AND_SCOPE_LOCKS",
        "head": git("rev-parse", "HEAD"),
        "base": BASE,
        "changed_paths": sorted(changed),
        "corrected_ada_source_pins": m["corrected_ada_source_pins"],
        "ref41_commit": ref_commit,
        "ref41_git_blob": m["reference"]["git_blob"],
        "ref41_bytes": len(ref_raw),
        "ref41_sha256": sha_bytes(ref_raw),
        "native_dispatch_hard_skips": 42,
        "fresh_python_calls_planned": 9,
        "corrected_ada_calls": 0,
        "historical_original_ada_calls": 0,
    })
    return m, ref_path

def read_artifact_metadata(artifact):
    p = EVIDENCE / ("artifact-" + str(artifact["id"]) + ".json")
    meta = json.loads(p.read_text(encoding="utf-8"))
    need(meta.get("id") == artifact["id"], "artifact ID mismatch")
    need(meta.get("name") == artifact["name"], "artifact name mismatch")
    need(meta.get("expired") is False, "source artifact expired")
    need(meta.get("digest") == "sha256:" + artifact["sha256"], "GitHub artifact digest metadata mismatch")
    return meta

def read_zip(artifact):
    p = EVIDENCE / artifact["file"]
    need(p.is_file(), "downloaded artifact missing: " + artifact["file"])
    raw = p.read_bytes()
    need(sha_bytes(raw) == artifact["sha256"], "downloaded artifact SHA256 mismatch: " + artifact["file"])
    z = zipfile.ZipFile(p)
    need(z.testzip() is None, "ZIP CRC failure: " + artifact["file"])
    return z

def source_blobs(z):
    txt = z.read("audit/source-blobs.txt").decode("ascii")
    found = {}
    for line in txt.splitlines():
        match = re.match(r"^\d+\s+blob\s+([0-9a-f]{40})\s+(.+)$", line)
        if match:
            found[match.group(2)] = match.group(1)
    return found

def verify_prior_ada_receipts(m):
    artifacts = {x["id"]: x for x in m["prior_artifacts"]}
    for a in m["prior_artifacts"]:
        read_artifact_metadata(a)
    z204 = read_zip(artifacts[15212166434])
    z205 = read_zip(artifacts[15212082304])
    for z, a in [(z204, artifacts[15212166434]), (z205, artifacts[15212082304])]:
        need(z.read("audit/QA_HEAD.txt").decode("ascii").strip() == a["qa_head"], "prior QA_HEAD mismatch")
        blobs = source_blobs(z)
        for path, expected in m["corrected_ada_source_pins"].items():
            need(blobs.get(path) == expected, "prior Ada artifact source pin mismatch: " + path)
    actual = {}
    r204 = json.loads(z204.read("evidence/result.json"))
    need(r204.get("exit") == 0 and r204.get("matched") is True, "v204 result not PASS")
    a204 = r204["actual"]
    need(len(a204) == 7 and a204[:2] == [-15055671, -15057695], "v204 input mismatch")
    need(not z204.read("evidence/stderr.txt"), "v204 stderr not empty")
    need(b"Exit status: 0" in z204.read("evidence/time.txt"), "v204 process exit evidence missing")
    out204_lines = z204.read("evidence/stdout.txt").decode("ascii").splitlines()
    out204 = next((line.split() for line in out204_lines if line.startswith("V204 ")), None)
    need(out204 is not None and list(map(int, out204[1:])) == a204, "v204 stdout/result mismatch")
    actual[(a204[0], a204[1])] = a204[2:]

    r205 = json.loads(z205.read("evidence/result.json"))
    expected_v205_targets = [x["t"] for x in m["cases"] if x["source"] == "v205"]
    actual_v205_targets = [x["t"] for x in r205.get("cases", [])]
    need(r205.get("exit") == 0 and r205.get("attempted") == 8 and r205.get("matched") == 8 and actual_v205_targets == expected_v205_targets, "v205 panel count/order/set mismatch")
    for case in m["cases"]:
        if case["source"] != "v205":
            continue
        t = case["t"]
        base = "evidence/case_" + str(t) + "/"
        row = json.loads(z205.read(base + "result.json"))
        need(row.get("matched") is True and row.get("actual") == row.get("expected"), "v205 case receipt not PASS: " + str(t))
        actual_row = row["actual"]
        need(len(actual_row) == 7 and actual_row[:2] == [case["c"], t], "v205 case input mismatch: " + str(t))
        need(not z205.read(base + "stderr.txt"), "v205 stderr not empty: " + str(t))
        need(b"Exit status: 0" in z205.read(base + "time.txt"), "v205 exit evidence missing: " + str(t))
        stdout_lines = z205.read(base + "stdout.txt").decode("ascii").splitlines()
        stdout = next((line.split() for line in stdout_lines if line.startswith("V205 ")), None)
        need(stdout is not None and list(map(int, stdout[1:])) == actual_row, "v205 stdout/result mismatch: " + str(t))
        actual[(case["c"], t)] = actual_row[2:]
    need(len(actual) == 9, "prior corrected-Ada receipts do not cover nine unique pairs")
    for case in m["cases"]:
        key = (case["c"], case["t"])
        need(actual.get(key) == case["corrected_ada_fields"], "manifest/prior corrected-Ada output mismatch: " + repr(key))
    return actual, {
        "v204_sha256": artifacts[15212166434]["sha256"],
        "v205_sha256": artifacts[15212082304]["sha256"],
        "v204_crc": "PASS",
        "v205_crc": "PASS",
        "prior_unique_pairs": len(actual),
        "prior_corrected_ada_calls": 9,
    }

def set_limits():
    resource.setrlimit(resource.RLIMIT_AS, (1073741824, 1073741824))
    resource.setrlimit(resource.RLIMIT_CPU, (175, 175))
    resource.setrlimit(resource.RLIMIT_FSIZE, (1048576, 1048576))

def worker(c, t, ref_path, expected_ref_sha):
    raw = ref_path.read_bytes()
    need(sha_bytes(raw) == expected_ref_sha, "worker REF-41 source hash mismatch")
    spec = importlib.util.spec_from_file_location("frozen_ref41_normative_reference", str(ref_path))
    need(spec is not None and spec.loader is not None, "cannot load REF-41 module")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    captured = io.StringIO()
    start = time.monotonic()
    with contextlib.redirect_stdout(captured):
        spec.loader.exec_module(module)
        calendar = module.NormativeCalendar()
        ids = calendar.calendar_date_ids(c, t)
    elapsed = time.monotonic() - start
    need(captured.getvalue() == "", "REF-41 emitted unexpected stdout")
    fields = [
        int(ids.year_number),
        int(ids.cutlet_name_index),
        int(ids.day_in_cutlet),
        int(ids.month_name_index),
        int(ids.day_in_month),
    ]
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return {
        "c": c, "t": t, "fields": fields,
        "elapsed_seconds": round(elapsed, 4),
        "peak_rss_kib": int(usage.ru_maxrss),
        "python": platform.python_version(),
        "ref41_sha256": expected_ref_sha,
    }

def run_one(c, t):
    m = load_manifest()
    ref_path = REF_ROOT / m["reference"]["path"]
    set_limits()
    result = worker(c, t, ref_path, m["reference"]["sha256"])
    sys.stdout.write(json.dumps(result, sort_keys=True) + "\n")

def run_all():
    m, ref_path = preflight()
    ada_actual, prior_audit = verify_prior_ada_receipts(m)
    write_json(EVIDENCE / "prior_ada_receipt_audit.json", prior_audit)
    summary = {
        "schema": "ISSUE29_V208_REF41_NINE_FRESH_COMPARISONS/1",
        "status": "INCOMPLETE",
        "head": git("rev-parse", "HEAD"),
        "reference_commit": m["reference"]["commit"],
        "expected": 9,
        "attempted": 0,
        "matched": 0,
        "cases": [],
        "fresh_original_python_calls": 0,
        "corrected_ada_calls": 0,
        "historical_original_ada_calls": 0,
        "whole_year_credit": 0,
        "soak": False,
        "engine_admission": False,
    }
    write_json(EVIDENCE / "results.json", summary)
    try:
        for i, case in enumerate(m["cases"], 1):
            c, t = case["c"], case["t"]
            key = (c, t)
            row = {
                "index": i, "c": c, "t": t,
                "corrected_ada_fields_from_immutable_receipt": ada_actual[key],
                "status": "STARTED",
            }
            summary["cases"].append(row)
            summary["attempted"] = i
            write_json(EVIDENCE / "results.json", summary)
            start = time.monotonic()
            proc = subprocess.run(
                [sys.executable, "-B", str(Path(__file__).resolve()), "--one", str(c), str(t)],
                cwd=ROOT, capture_output=True, text=True, timeout=180,
                env={**os.environ, "PYTHONHASHSEED": "0"},
                preexec_fn=set_limits,
            )
            row["process_exit"] = proc.returncode
            row["wall_seconds"] = round(time.monotonic() - start, 4)
            row["stdout_sha256"] = sha_bytes(proc.stdout.encode("utf-8"))
            row["stderr_sha256"] = sha_bytes(proc.stderr.encode("utf-8"))
            row["stderr_bytes"] = len(proc.stderr.encode("utf-8"))
            need(proc.returncode == 0, "REF-41 worker failed at pair " + repr(key) + ": " + proc.stderr[-2000:])
            need(proc.stderr == "", "REF-41 worker stderr not empty at pair " + repr(key))
            lines = proc.stdout.splitlines()
            need(len(lines) == 1, "REF-41 worker stdout is not exactly one JSON line")
            py = json.loads(lines[0])
            need(py["c"] == c and py["t"] == t, "REF-41 worker input mismatch")
            need(py["ref41_sha256"] == m["reference"]["sha256"], "REF-41 worker source mismatch")
            row["python_fields"] = py["fields"]
            row["python_elapsed_seconds"] = py["elapsed_seconds"]
            row["python_peak_rss_kib"] = py["peak_rss_kib"]
            need(py["fields"] == ada_actual[key], "fresh REF-41 mismatch at pair " + repr(key))
            row["status"] = "MATCH"
            summary["matched"] += 1
            summary["fresh_original_python_calls"] += 1
            write_json(EVIDENCE / "results.json", summary)
        need(summary["matched"] == 9, "not all nine fresh Python comparisons matched")
        summary["status"] = "PASS_9_OF_9_FRESH_REF41_MATCHES_CORRECTED_ADA_RECEIPTS_NOT_YEAR"
    except subprocess.TimeoutExpired as ex:
        if summary["cases"]:
            summary["cases"][-1]["status"] = "TIMEOUT_NO_RETRY"
        summary["status"] = "FAIL_TIMEOUT_STOP"
        summary["error"] = str(ex)
        raise
    except BaseException as ex:
        if summary["cases"] and summary["cases"][-1]["status"] == "STARTED":
            summary["cases"][-1]["status"] = "FAIL_STOP_NO_RETRY"
        summary["status"] = "FAIL_STOP_NO_RETRY"
        summary["error"] = str(ex)
        raise
    finally:
        summary["attempted"] = len(summary["cases"])
        summary["corrected_ada_calls"] = 0
        summary["historical_original_ada_calls"] = 0
        summary["whole_year_credit"] = 0
        summary["soak"] = False
        write_json(EVIDENCE / "results.json", summary)
        if summary["status"].startswith("PASS_"):
            lines = ["c,t,year,cutlet_index,day_in_cutlet,month_index,day_in_month"]
            for row in summary["cases"]:
                lines.append(",".join(map(str, [row["c"], row["t"], *row["python_fields"]])))
            (EVIDENCE / "matched-nine.csv").write_text("\n".join(lines) + "\n", encoding="ascii")

if __name__ == "__main__":
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) == 4 and sys.argv[1] == "--one":
        run_one(int(sys.argv[2]), int(sys.argv[3]))
    elif len(sys.argv) == 2 and sys.argv[1] == "preflight":
        preflight()
    elif len(sys.argv) == 1:
        run_all()
    else:
        raise SystemExit("usage: v208_ref41_nine_compare.py [preflight|--one C T]")
