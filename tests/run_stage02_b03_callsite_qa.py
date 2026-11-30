#!/usr/bin/env python3
"""Build and execute a bounded, instrumented B03 call-site QA copy."""
import argparse
import hashlib
import json
import os
import pathlib
import re
import signal
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import run_stage02_b03_alias_safe_qa as prior

SOURCE = "oracle/normative_calendar_wide.wat"
SOURCE_BLOB = "70267bb5730678f81d6138a2224d6b8d9a193eb8"
IMMUTABLE_BLOBS = {
    "oracle/normative_calendar_wide.wat": "70267bb5730678f81d6138a2224d6b8d9a193eb8",
    "src/monster_bootstrap.wat": "a803abe599de3b8df4f9ad0afd1136c2442cb2aa",
    "src/wide_integer.wat": "511e005f4cb47829aeb0d225d590774c64789027",
    "src/source_language_catalog.wat": "736d4359e56273c985728096e35d21ee289ab9c8",
    "catalog/source_language_catalog.tsv": "cc03345cd5786fde57badece1f943e90b8a0db62",
    "ARCHITECTURE_STAGE01.md": "c348f6ab2815bc94fd625d9b1b2489d8dd76419d",
    "DEVELOPMENT_STAGE.md": "8e9e1a01d1a1d68772b5ed4f0a1d4fc70c420226",
    "STAGE02_DISCOVERY01_CONTRACT.md": "323820f4f1f644fdfb8910560e64102ba5ec2515",
}
EXPECTED_SITES = [
    (318, "$build_stones", "(global.get $TMP2)"),
    (374, "$build_hidden", "(global.get $TMP2)"),
    (402, "$build_visible", "(global.get $TMP2)"),
    (462, "$initial_bowls", "(global.get $TMP2)"),
    (464, "$initial_bowls", "(global.get $TMP1)"),
    (489, "$apply_drops", "(global.get $TMP2)"),
    (509, "$apply_drops", "(global.get $TMP2)"),
    (526, "$post_stir12", "(global.get $TMP2)"),
    (541, "$post_stir12", "(global.get $TMP2)"),
    (578, "$ask", "(global.get $TMP2)"),
    (582, "$ask", "(global.get $TMP2)"),
    (584, "$ask", "(global.get $TMP2)"),
    (757, "$w_mag_to_saved", "(local.get $dst)"),
    (768, "$day_count_wide", "(local.get $dst)"),
    (776, "$work_counts_wide", "(call $count (i32.const 3))"),
    (848, "$ring_step_residue", "(local.get $x)"),
]

QA_GLOBALS = r"""
  ;; QA-only event log; memory grows to 160 MiB, outside production state.
  (global $QA_BASE i32 (i32.const 100663296))
  (global $QA_CAP i32 (i32.const 131072))
  (global $QA_COUNT (mut i32) (i32.const 0))
"""

QA_FUNCTIONS = r"""
  (func $qa_copy_cell64 (param $dst i32) (param $src i32)
    (local $i i32)
    (local.set $i (i32.const 0))
    (block $qa_copy_done
      (loop $qa_copy_again
        (br_if $qa_copy_done (i32.ge_u (local.get $i) (i32.const 16)))
        (i32.store
          (i32.add (local.get $dst) (i32.mul (local.get $i) (i32.const 4)))
          (i32.load
            (i32.add (local.get $src) (i32.mul (local.get $i) (i32.const 4)))))
        (local.set $i (i32.add (local.get $i) (i32.const 1)))
        (br $qa_copy_again))))
  (func $qa_r_add_small
    (param $site i32) (param $dst i32) (param $a i32) (param $x i32)
    (local $n i32) (local $record i32)
    (local.set $n (global.get $QA_COUNT))
    (if (i32.ge_u (local.get $n) (global.get $QA_CAP)) (then unreachable))
    (local.set $record
      (i32.add (global.get $QA_BASE)
        (i32.mul (local.get $n) (i32.const 272))))
    (i32.store (local.get $record) (local.get $site))
    (i32.store offset=4 (local.get $record) (local.get $dst))
    (i32.store offset=8 (local.get $record) (local.get $a))
    (i32.store offset=12 (local.get $record) (local.get $x))
    (call $qa_copy_cell64 (i32.add (local.get $record) (i32.const 16)) (local.get $a))
    (call $qa_copy_cell64 (i32.add (local.get $record) (i32.const 80)) (local.get $dst))
    (call $r_add_small (local.get $dst) (local.get $a) (local.get $x))
    (call $qa_copy_cell64 (i32.add (local.get $record) (i32.const 144)) (local.get $a))
    (call $qa_copy_cell64 (i32.add (local.get $record) (i32.const 208)) (local.get $dst))
    (global.set $QA_COUNT (i32.add (local.get $n) (i32.const 1))))
  (func (export "qa_log_reset")
    (if (i32.eq (memory.grow (i32.const 1536)) (i32.const -1)) (then unreachable))
    (global.set $QA_COUNT (i32.const 0)))
  (func (export "qa_log_count") (result i32) (global.get $QA_COUNT))
  (func (export "qa_log_base") (result i32) (global.get $QA_BASE))
  (func (export "qa_sauce_wide") (param $c i64) (param $t i64)
    (local $cw i32) (local $tw i32)
    (local.set $cw (call $w_from_i64 (local.get $c)))
    (local.set $tw (call $w_from_i64 (local.get $t)))
    (call $sauce_wide (local.get $cw) (local.get $tw)))
  (func (export "qa_ask") (param $bowlId i32) (param $seal i32) (result i32)
    (call $ask (local.get $bowlId) (local.get $seal) (global.get $TMP4)))
  (func (export "qa_ring_step") (param $value i32) (result i32)
    (call $r_from_u64 (global.get $TMP4) (i64.extend_i32_u (local.get $value)))
    (call $ring_step_residue (global.get $TMP4) (i32.const 1))
    (call $r_mod_small (global.get $TMP4) (i32.const 1000003)))
"""

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def git_blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def strip_line_comments(source):
    return re.sub(r";;[^\n]*", lambda m: " " * len(m.group(0)), source)

def read_expr(source, pos):
    while pos < len(source) and source[pos].isspace():
        pos += 1
    if pos >= len(source):
        raise ValueError("unexpected end while reading WAT expression")
    start = pos
    if source[pos] != "(":
        while pos < len(source) and not source[pos].isspace() and source[pos] != ")":
            pos += 1
        return source[start:pos], pos
    depth = 0
    quoted = False
    escaped = False
    while pos < len(source):
        ch = source[pos]
        if quoted:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                quoted = False
        elif ch == '"':
            quoted = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return source[start:pos + 1], pos + 1
        pos += 1
    raise ValueError("unbalanced WAT expression")

def top_items(expr):
    if not expr.startswith("("):
        raise ValueError("expected WAT list")
    items = []
    pos = 1
    while True:
        while pos < len(expr) and expr[pos].isspace():
            pos += 1
        if pos >= len(expr):
            raise ValueError("unterminated WAT list")
        if expr[pos] == ")":
            return items
        item, pos = read_expr(expr, pos)
        items.append(item)

def function_body(source, name):
    match = re.search(r"\(func\s+" + re.escape(name) + r"(?=\s|\))", source)
    if not match:
        raise ValueError("missing function " + name)
    expr, _ = read_expr(source, match.start())
    return expr

def norm(expr):
    return re.sub(r"\s+", " ", expr.strip())

def audit(out):
    raw = pathlib.Path(SOURCE).read_bytes()
    actual_blob = git_blob_sha(raw)
    if actual_blob != SOURCE_BLOB:
        raise RuntimeError("locked normative WAT blob mismatch: " + actual_blob)
    immutable = {}
    for path, expected in IMMUTABLE_BLOBS.items():
        blob = git_blob_sha(pathlib.Path(path).read_bytes())
        if blob != expected:
            raise RuntimeError("immutable source drift: " + path + " " + blob)
        immutable[path] = blob

    clean = strip_line_comments(raw.decode("utf-8"))
    matches = list(re.finditer(r"\(call\s+\$r_add_small(?=\s|\))", clean))
    if len(matches) != len(EXPECTED_SITES):
        raise RuntimeError("expected 16 r_add_small call sites, found " + str(len(matches)))

    function_matches = list(re.finditer(r"\(func\s+(\$[A-Za-z0-9_]+)", clean))
    sites = []
    for index, match in enumerate(matches, 1):
        expr, _ = read_expr(clean, match.start())
        items = top_items(expr)
        if len(items) != 5 or items[0] != "call" or items[1] != "$r_add_small":
            raise RuntimeError("cannot parse r_add_small call site " + str(index))
        caller_match = None
        for candidate in function_matches:
            if candidate.start() < match.start():
                caller_match = candidate
            else:
                break
        if caller_match is None:
            raise RuntimeError("call site has no containing function")
        caller = caller_match.group(1)
        line = clean.count("\n", 0, match.start()) + 1
        dst, src, delta = items[2:]
        expected_line, expected_caller, expected_src = EXPECTED_SITES[index - 1]
        if (line, caller, norm(src)) != (expected_line, expected_caller, norm(expected_src)):
            raise RuntimeError(
                "call-site drift at id " + str(index) +
                ": got line=" + str(line) + " caller=" + caller + " src=" + norm(src)
            )
        sites.append({
            "site_id": index,
            "line": line,
            "caller": caller,
            "dst": norm(dst),
            "src": norm(src),
            "delta": norm(delta),
            "in_place_expression": norm(dst) == norm(src),
            "source_is_tmp1": norm(src) == "(global.get $TMP1)",
        })

    alias_sites = [x["site_id"] for x in sites if x["source_is_tmp1"]]
    if alias_sites != [5]:
        raise RuntimeError("expected sole TMP1 source alias at site 5, got " + repr(alias_sites))

    add_small = function_body(clean, "$r_add_small")
    add = function_body(clean, "$r_add")
    initial = function_body(clean, "$initial_bowls")
    if "(call $from_u64 (global.get $TMP1) (i64.extend_i32_u (local.get $x)))" not in add_small:
        raise RuntimeError("original r_add_small scratch contract changed")
    if "(call $r_add (local.get $dst) (local.get $a) (global.get $TMP1))" not in add_small:
        raise RuntimeError("original r_add_small source transfer changed")
    if "(call $add (global.get $TMP0) (local.get $a) (local.get $b))" not in add:
        raise RuntimeError("r_add TMP0 intermediate missing")
    if "(call $save_big (local.get $dst) (global.get $TMP0))" not in add:
        raise RuntimeError("r_add destination commit path changed")
    square = "(call $r_square (global.get $TMP1) (global.get $TMP2))"
    site5_expr = norm(read_expr(clean, matches[4].start())[0])
    if square not in initial or initial.index(square) >= initial.index(site5_expr):
        raise RuntimeError("initial_bowls no longer squares into TMP1 before the aliased call")

    tmp7 = re.search(r"\(global\s+\$TMP7\s+i32\s+\(i32\.const\s+(\d+)\)\)", clean)
    stones = re.search(r"\(global\s+\$STONES\s+i32\s+\(i32\.const\s+(\d+)\)\)", clean)
    if not tmp7 or not stones:
        raise RuntimeError("scratch map symbols missing")
    tmp7_addr, stones_addr = int(tmp7.group(1)), int(stones.group(1))
    tmp8_addr = 4672
    if tmp7_addr != 4608 or stones_addr != 8192 or tmp8_addr != tmp7_addr + 64 or tmp8_addr + 64 > stones_addr:
        raise RuntimeError("reserved TMP8 cell is not disjoint from existing scratch/data")

    sauce_wide = function_body(clean, "$sauce_wide")
    required_wide = ["$init_m", "$build_stones", "$work_counts_wide", "$build_hidden",
                     "$build_visible", "$initial_bowls", "$apply_drops", "$post_stir12"]
    positions = [sauce_wide.find("(call " + name) for name in required_wide]
    if any(p < 0 for p in positions) or positions != sorted(positions):
        raise RuntimeError("sauce_wide call-chain order changed")
    ask = function_body(clean, "$ask")
    ring = function_body(clean, "$ring_step_residue")
    choose = function_body(clean, "$choose_922")
    if len(re.findall(r"\(call\s+\$r_add_small(?=\s|\))", ask)) != 3:
        raise RuntimeError("ask must retain its three audited r_add_small sites")
    if len(re.findall(r"\(call\s+\$r_add_small(?=\s|\))", ring)) != 1:
        raise RuntimeError("ring_step_residue site missing or duplicated")
    if "(call $ring_step_residue" not in choose:
        raise RuntimeError("choose_922 no longer reaches ring_step_residue")

    report = {
        "project_id": "PC-BRANCH-WAT-SPANISH",
        "branch": "WAT+Español",
        "classification": "STATIC_SOURCE_AND_CALLSITE_AUDIT",
        "result": "PASS",
        "source_git_blob": actual_blob,
        "source_sha256": sha256(raw),
        "immutable_blobs": immutable,
        "callsite_count": len(sites),
        "in_place_expression_sites": [x["site_id"] for x in sites if x["in_place_expression"]],
        "alias_conflicts": alias_sites,
        "call_sites": sites,
        "root_cause": {
            "caller": "$initial_bowls",
            "site_id": 5,
            "line": 464,
            "sequence": "r_square(TMP1,TMP2) -> r_add_small(bowl(id),TMP1,id)",
            "helper_overwrites": "TMP1",
            "r_add_uses_intermediate": "TMP0",
            "qa_only_repair": "TMP8@4672",
        },
        "call_chain": {
            "wide_sauce": required_wide,
            "ask_sites": 3,
            "ring_step_reached_by": "$choose_922",
        },
        "production_source_modified": False,
        "stage02_accepted": False,
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "callsite-audit.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report

def prepare(out):
    report = audit(out)
    prior.prepare(out)
    wat_path = out / "qa_alias_safe.wat"
    source = wat_path.read_text(encoding="utf-8")
    original_calls = len(re.findall(r"\(call\s+\$r_add_small(?=\s|\))", source))
    if original_calls != 16:
        raise RuntimeError("prepared source has unexpected r_add_small count: " + str(original_calls))
    counter = {"value": 0}
    def instrument(_match):
        counter["value"] += 1
        return "(call $qa_r_add_small (i32.const " + str(counter["value"]) + ")"
    source, replaced = re.subn(r"\(call\s+\$r_add_small(?=\s|\))", instrument, source)
    if replaced != 16 or counter["value"] != 16:
        raise RuntimeError("failed to instrument exactly 16 call sites")

    tmp8_line = "  (global $TMP8 i32 (i32.const 4672))"
    if source.count(tmp8_line) != 1:
        raise RuntimeError("QA scratch cell declaration missing or duplicated")
    source = source.replace(tmp8_line, tmp8_line + "\n" + QA_GLOBALS.rstrip(), 1)
    source = source.rstrip()
    if not source.endswith(")"):
        raise RuntimeError("prepared WAT module terminator missing")
    source = source[:-1] + "\n" + QA_FUNCTIONS + "\n)\n"
    instrumented = out / "qa_callsite.wat"
    instrumented.write_text(source, encoding="utf-8")
    raw = instrumented.read_bytes()
    receipt = {
        "project_id": "PC-BRANCH-WAT-SPANISH",
        "branch": "WAT+Español",
        "scope": "TEMPORARY_INSTRUMENTED_QA_COPY_ONLY",
        "source_git_blob": SOURCE_BLOB,
        "source_sha256": report["source_sha256"],
        "callsite_count_instrumented": replaced,
        "site_ids": list(range(1, 17)),
        "helper_scratch_change": "TMP1 -> TMP8@4672 in temporary copy only",
        "snapshot_record_bytes": 272,
        "snapshot_fields": ["site", "dst", "src", "delta", "src_before_64", "dst_before_64", "src_after_64", "dst_after_64"],
        "qa_log_base": 100663296,
        "qa_log_capacity": 131072,
        "memory_growth_pages": 1536,
        "instrumented_wat_sha256": sha256(raw),
        "independent_year_oracle": "tests/stage02_b03_signed_year_oracle.py",
        "original_normative_wat_modified": False,
        "production_source_modified": False,
        "stage02_accepted": False,
    }
    (out / "callsite-instrumentation-receipt.json").write_text(
        json.dumps(receipt, indent=2) + "\n", encoding="utf-8"
    )
    prior.expected(out)
    print(json.dumps(receipt, separators=(",", ":"), ensure_ascii=False))

def rss_bytes(pid):
    try:
        for line in pathlib.Path("/proc/" + str(pid) + "/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) * 1024
    except (FileNotFoundError, ProcessLookupError, PermissionError):
        pass
    return None

def execute(out):
    wasm = out / "qa_callsite.wasm"
    expected = out / "expected.json"
    audit_path = out / "callsite-audit.json"
    if not wasm.is_file() or not expected.is_file() or not audit_path.is_file():
        raise RuntimeError("required prepared QA files are missing")
    stdout_path, stderr_path = out / "stdout.jsonl", out / "stderr.txt"
    events_path = out / "callsite-events.jsonl"
    command = [
        "node", "--max-old-space-size=256",
        "tests/stage02_b03_callsite_qa.mjs",
        str(wasm), str(expected), str(audit_path), str(events_path),
    ]
    started = time.monotonic()
    deadline = started + 300
    rss_limit = 1024 ** 3
    peak = 0
    timed_out = False
    over = False
    with stdout_path.open("w", encoding="utf-8") as stdout, stderr_path.open("w", encoding="utf-8") as stderr:
        process = subprocess.Popen(command, stdout=stdout, stderr=stderr, start_new_session=True, text=True)
        while process.poll() is None:
            current = rss_bytes(process.pid)
            if current is not None:
                peak = max(peak, current)
                if current > rss_limit:
                    over = True
            if over or time.monotonic() > deadline:
                timed_out = not over
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                break
            time.sleep(0.05)
        try:
            code = process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            code = process.wait()

    def file_sha(path):
        return sha256(path.read_bytes()) if path.is_file() else None

    receipt = {
        "project_id": "PC-BRANCH-WAT-SPANISH",
        "native_runtime": "Node.js WebAssembly + WABT-compiled temporary QA module",
        "native_executed": True,
        "exit_code": code,
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "watchdog_seconds": 300,
        "rss_limit_bytes": rss_limit,
        "peak_sampled_rss_bytes": peak,
        "timed_out": timed_out,
        "rss_limit_exceeded": over,
        "source_git_blob": SOURCE_BLOB,
        "callsite_audit_sha256": file_sha(audit_path),
        "expected_sha256": file_sha(expected),
        "instrumented_wat_sha256": file_sha(out / "qa_callsite.wat"),
        "instrumented_wasm_sha256": file_sha(wasm),
        "callsite_events_sha256": file_sha(events_path),
        "stdout_sha256": file_sha(stdout_path),
        "stderr_sha256": file_sha(stderr_path),
    }
    (out / "execution-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, separators=(",", ":"), ensure_ascii=False))
    if code != 0 or timed_out or over or not events_path.is_file():
        raise RuntimeError("B03 callsite QA failed: " + json.dumps(receipt, separators=(",", ":")))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("audit", "prepare", "execute"))
    parser.add_argument("evidence_dir")
    args = parser.parse_args()
    os.chdir(ROOT)
    out = pathlib.Path(args.evidence_dir)
    out.mkdir(parents=True, exist_ok=True)
    if args.mode == "audit":
        report = audit(out)
        print(json.dumps(report, separators=(",", ":"), ensure_ascii=False))
    elif args.mode == "prepare":
        prepare(out)
    else:
        execute(out)

if __name__ == "__main__":
    main()
