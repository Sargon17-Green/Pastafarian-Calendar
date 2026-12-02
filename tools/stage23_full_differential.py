#!/usr/bin/env python3
"""Owner-authorized Stage23 bounded full differential: freeze 55 pairs, first exact-original probe."""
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
# Direct script execution puts the branch tools directory ahead of PYTHONPATH.
# Put the exact locked checkout first, before either module or its dependency loads.
sys.path.insert(0, str(LOCK / "tools"))
import stage23_differential as diff
import stage23_measure as measure
E = ROOT / "evidence/stage23_full_differential"
SOURCE = "422874de123623dc262eecc80e3624fc9f02c281"
RUNTIME = "eb3135565a8670cced3f6bbca4dbf7b014c45634"
LIMIT = 2 * 1024**3
TIMEOUT = 600

def sha(b):
    return hashlib.sha256(b).hexdigest()

def git(*args, cwd=ROOT):
    return subprocess.check_output(["git", *args], cwd=cwd).decode().strip()

def dump(name, obj):
    (E / name).write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")

def pinned(path, blob=None):
    data = (LOCK / path).read_bytes()
    assert data == subprocess.check_output(["git", "show", SOURCE + ":" + path], cwd=LOCK)
    if blob is not None:
        assert git("rev-parse", SOURCE + ":" + path, cwd=LOCK) == blob
    dst = E / "source" / path
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    return data

def normalize(row):
    return {k: list(map(int, v)) for k,v in row.items() if k != "lastBatch"}

def corpus(js):
    os.chdir(LOCK)
    try:
        st, boundary = diff.oracle()
        raw = subprocess.check_output(["node", "tools/preintegration_op57_design_oracle.mjs"], timeout=30)
    finally:
        os.chdir(ROOT)
    base = json.loads(raw)
    assert base["caseCount"] == len(base["records"]) == 48
    rows = {}
    for r in boundary:
        rows[tuple(r["pair"])] = r
    for r in base["records"]:
        n = normalize(r)
        key = tuple(n["pair"])
        assert diff.solve(*key, st) == n
        if key in rows:
            assert rows[key] == n
        else:
            rows[key] = n
    assert len(rows) == 55
    extra = [tuple(r["pair"]) for r in boundary if tuple(r["pair"]) not in
             {tuple(map(int, b["pair"])) for b in base["records"]}]
    assert len(extra) == 7
    # Modify only the case list; independently verify the original 48 records unchanged.
    anchor = b" const baseline=pairs.map(([c,t])=>solve(c,t));"
    assert js.count(anchor) == 1
    insertion = (" pairs.push(" + ",".join(f"[{c}n,{t}n]" for c,t in extra) + ");\n").encode()
    extended = js.replace(anchor, insertion + anchor, 1)
    assert extended.replace(insertion, b"", 1) == js
    path = E / "extended_input_only_oracle.mjs"
    path.write_bytes(extended)
    x = json.loads(subprocess.check_output(["node", str(path)], timeout=30))
    assert x["caseCount"] == len(x["records"]) == 55
    assert x["records"][:48] == base["records"]
    assert [list(v) for v in st] == [list(map(int, v)) for v in x["stones"]]
    assert {tuple(map(int,r["pair"])):normalize(r) for r in x["records"]} == rows
    (E / "original_oracle.json").write_bytes(raw)
    dump("corpus.json", {"stones": st, "records": list(rows.values())})
    return st, list(rows.values()), sha(extended)

def run():
    E.mkdir(parents=True, exist_ok=False)
    head = os.environ["SOURCE_PIN"]
    assert git("rev-parse", "HEAD") == head
    assert os.environ["GITHUB_REF"] == "refs/heads/FALSE+العربية"
    assert git("rev-parse", "HEAD", cwd=LOCK) == SOURCE
    assert git("rev-parse", "HEAD", cwd=ROOT/"upstream_src") == RUNTIME
    assert os.environ["RUNTIME_PIN"] == RUNTIME
    assert measure.LIMIT == LIMIT and measure.RT == RUNTIME
    src = pinned("src/monster_bootstrap.false", "f3e51dabc3c4afc95ad75ea79c572f5024f75a38")
    bigint = pinned("src/bigint.false", "1e8de1147ba46cd0eb75a47f24673bbd9783946f")
    js = pinned("tools/preintegration_op57_design_oracle.mjs", "c04b450b40ec6b093fbc48e5f4c4212c427a2eca")
    pinned("test/normative_reference.false")
    pinned("tools/stage23_measure.py")
    pinned("tools/stage23_differential.py")
    assert Path(diff.__file__).resolve() == LOCK/"tools/stage23_differential.py"
    assert Path(measure.__file__).resolve() == LOCK/"tools/stage23_measure.py"
    assert diff.measure is measure
    print("LOCKED_IMPORTS_OK", diff.__file__, measure.__file__, flush=True)
    for name in ("RUN_STAGE23.md", "tools/stage23_full_differential.py",
                 ".github/workflows/false-arabic-stage23-full-differential.yml"):
        data = (ROOT/name).read_bytes()
        assert data == subprocess.check_output(["git", "show", head + ":" + name])
        dst = E / "qa_source" / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
    st, rows, extended_sha = corpus(js)
    # First new probe only: existing uninstrumented MIN/MAX evidence is not rerun.
    row = rows[1]
    assert row["pair"] == [-(1<<63), (1<<63)-1]
    instr, inline, scalar = diff.instrument(src.decode(), st, row)
    assert scalar == 318
    body, outer = measure.fixture(row)
    # Add table freshness and distinctness without introducing heap allocations.
    anchor = "o;1+g;!v:o;2+g;!u:\n"
    assert body.count(anchor) == 1
    extra = [
        'v;y;<["S23_FULL_BOWLS_FRESH"0 0/]?',
        'u;y;<["S23_FULL_ORDER_FRESH"0 0/]?',
        'v;o;=["S23_FULL_BOWLS_ROOT_ALIAS"0 0/]?',
        'u;o;=["S23_FULL_ORDER_ROOT_ALIAS"0 0/]?',
    ]
    body = body.replace(anchor, anchor + "\n".join(extra) + "\n", 1)
    path = E / "min_max_original_instrumented.false"
    program = bigint + b"\n" + instr.encode() + b"\n" + body.encode()
    path.write_bytes(program)
    (E/"instrumented_bootstrap.false").write_bytes(instr.encode())
    report = {
        "project_id":"PC-BRANCH-FALSE-ARABIC", "workflow_head":head,
        "source_lock":SOURCE,"runtime_pin":RUNTIME,
        "runtime_binary_sha256":sha((ROOT/"upstream/false_int").read_bytes()),
        "source_sha256":{str(p.relative_to(E/"source")):sha(p.read_bytes()) for p in (E/"source").rglob("*") if p.is_file()},
        "qa_source_sha256":{str(p.relative_to(E/"qa_source")):sha(p.read_bytes()) for p in (E/"qa_source").rglob("*") if p.is_file()},
        "corpus_pairs":len(rows), "independent_math_agreement_pairs":len(rows),
        "corpus_sha256":sha((E/"corpus.json").read_bytes()),
        "extended_oracle_sha256":extended_sha, "pair":row["pair"],
        "scalar_checkpoints":scalar,"inline_cell_assertions":inline,"outer_assertions":outer,
        "additional_table_assertions":len(extra),"program_sha256":sha(program),
        "original_locked_source":True,"qa_assertions_only":True,"guarded_overlay":False,
        "timeout_seconds":TIMEOUT,"address_space_limit_bytes":LIMIT,
        "native_executed":False,"probe_pass":False,"stage_acceptance":False,"production_promotion":False,
    }
    dump("receipt.json",report)
    measure.E = E
    measure.framing_preflight()
    start = time.monotonic()
    cmd = ["/usr/bin/time","-v","-o",str(E/"time.txt"),"upstream/false_int","-e",str(path)]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          start_new_session=True,preexec_fn=measure.limits) as p:
        try:
            out,err=p.communicate(timeout=TIMEOUT)
            code=p.returncode
        except subprocess.TimeoutExpired:
            os.killpg(p.pid,signal.SIGKILL)
            out,err=p.communicate()
            code=124
    elapsed=time.monotonic()-start
    (E/"stdout.txt").write_bytes(out)
    (E/"stderr.txt").write_bytes(err)
    (E/"exit_code.txt").write_text(str(code)+"\n")
    heap=measure.parse_heap(out)
    timing=(E/"time.txt").read_text() if (E/"time.txt").exists() else ""
    m=re.search(r"Maximum resident set size \(kbytes\):\s*(\d+)",timing)
    rss=int(m.group(1)) if m else None
    passed=code==0 and not err and heap is not None and heap>0 and rss is not None and 0<rss<=LIMIT//1024 and elapsed<=TIMEOUT
    report.update(native_executed=True,exit_code=code,elapsed_seconds=round(elapsed,3),
                  stdout_sha256=sha(out),stderr_sha256=sha(err),heap_cells=heap,
                  peak_rss_kib=rss,probe_pass=passed)
    dump("receipt.json",report)
    print(json.dumps(report,sort_keys=True))
    if not passed:
        raise SystemExit(1)

if __name__ == "__main__":
    changed = set(subprocess.check_output(
        ["git", "diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD"], cwd=ROOT
    ).decode().splitlines())
    matrix_commit = ".github/workflows/false-arabic-stage23-full-differential.yml" in changed
    if matrix_commit and os.environ.get("STAGE23_FORCE_ORIGINAL_MINMAX") != "1":
        print(json.dumps({
            "project_id": "PC-BRANCH-FALSE-ARABIC",
            "status": "SKIPPED_DUPLICATE_ORIGINAL_MIN_MAX_FOR_MATRIX_COMMIT",
            "head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip(),
        }, sort_keys=True))
    else:
        run()
