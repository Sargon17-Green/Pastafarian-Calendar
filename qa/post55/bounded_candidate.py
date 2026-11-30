#!/usr/bin/env python3
"""Bounded Post55 candidate differential against frozen numeric results and approved UTF-8 catalog docs."""
import hashlib, json, os, pwd, re, subprocess, sys, time, uuid
from pathlib import Path

BASE = "67525d059056cb06e05a0c94983848a26cdc98f0"
APPROVED_CATALOG_COMMIT = "3dac90a39dd99b0a2f950351c0bd40ec21b8f213"
DOCS_BLOB = "889e89aaf273a3cd43a50366314cffe061444202"
CATALOG_CODE_BLOB = "d6ff3e6452e363f9f1b25773f8ebcb9084e0bd89"
CATALOG_CODE_SHA256 = "76073248c70cd907a09c503a6c4705e5c04cf5d53a6534c1ea070104297e606b"
ARCHIVE_SHA256 = "eea40dca82d0fb900e04860b12f953aa3126166ebc92f822872dc5b19e2af854"
EXPECTED_SHA256 = "66726a0cbc1eb87aa6a960c9b475c2bc69a334aff76263ea593d2f063187ff0d"
SOURCE_HASHES = {
    "corpus.json": "3551c96dcdb73cada70e60919d0b70d049d0ac95e6f3edd6f6c4565c26572905",
    "phase_oracle.js": "d6b8ec5f9c67453dc9bf6cb61ab9557fe8dce805234fb6d3f790f0f2329bf5f7",
    "partial_date_oracle.js": "8326350e48664a1ba8c834c53c9bfe21b1dc370807210c7331b7021527d41db6",
    "date_oracle.js": "28dc1f9f68ec6dce8b4b8f018a40e2688962c6453f190fca3c6675a23901af05",
    "bounded_oracle.py": "72f8356c019e7fd9f15c75a5810d2dee6f38e5c902f020e4a1ddccef3c71f2f6",
}
MONTH_SENTINELS = {1: "ሸክላ", 8: "ካርሹማቭ", 30: "ዝፍት", 31: "መብራት", 36: "ሱሳ"}
CUTLET8 = "ቄጠማ"
LIMIT, WALL = 2147483648, 120
CG = Path("/sys/fs/cgroup")
REPO = Path(__file__).resolve().parents[2]
QA = REPO / "qa/post55"


def die(s): raise RuntimeError(s)
def read(p): return p.read_text(encoding="utf-8").strip()
def write(p, v): p.write_text(str(v) + "\n", encoding="utf-8")
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def ev(p): return {k: int(v) for k, v in (x.split() for x in read(p).splitlines())}

def git(*args):
    p = subprocess.run(["git", "-c", f"safe.directory={REPO}", *args], cwd=REPO,
                       text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode: die(f"git {' '.join(args)} failed: {p.stderr.strip()}")
    return p.stdout.strip()

def table(doc, heading, count):
    lines = doc.splitlines()
    try: start = next(i for i, x in enumerate(lines) if x.strip() == heading)
    except StopIteration: die("missing approved docs section: " + heading)
    stop = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    found = {}
    for line in lines[start + 1:stop]:
        m = re.fullmatch(r"\|\s*(\d+)\s*\|\s*(.*?)\s*\|", line.strip())
        if not m: continue
        i, name = int(m.group(1)), m.group(2)
        if not name or i in found or any(c in name for c in "|\t\n"):
            die("invalid/duplicate catalog name in " + heading)
        found[i] = name
    if sorted(found) != list(range(1, count + 1)): die("non-contiguous catalog indices in " + heading)
    return found

def verify_repo():
    git("merge-base", "--is-ancestor", BASE, "HEAD")
    git("merge-base", "--is-ancestor", APPROVED_CATALOG_COMMIT, "HEAD")
    names = git("diff", "--name-only", BASE, "HEAD", "--", "pastafari").splitlines()
    if names != ["pastafari/source_language_catalog.v"]: die("unexpected pastafari changes since freeze: " + repr(names))
    d = git("diff", "--unified=0", BASE, "HEAD", "--", "pastafari/source_language_catalog.v")
    changed = [x for x in d.splitlines() if (x.startswith("+") and not x.startswith("+++")) or (x.startswith("-") and not x.startswith("---"))]
    if changed != ["-\t\t'ግቻ',", "+\t\t'ቄጠማ',"]: die("catalog source diff is not the exact approved cutlet-8 restore")
    if git("rev-parse", "HEAD:docs/SOURCE_LANGUAGE_CATALOG.md") != DOCS_BLOB: die("approved docs blob changed")
    if git("rev-parse", "HEAD:pastafari/source_language_catalog.v") != CATALOG_CODE_BLOB: die("catalog code blob changed")
    if digest(REPO / "pastafari/source_language_catalog.v") != CATALOG_CODE_SHA256: die("catalog source SHA256 mismatch")
    if read(REPO / "CANONICAL_NAMES_LOCK.sha256") != CATALOG_CODE_SHA256 + "  pastafari/source_language_catalog.v":
        die("canonical names lock mismatch")

def expected_map(path):
    if digest(path) != EXPECTED_SHA256: die("frozen expected-numeric.json SHA256 mismatch")
    e = json.loads(path.read_text(encoding="utf-8"))
    if (e.get("schema"), e.get("catalog_names"), e.get("source_sha"), e.get("source_sha256")) != (
        "post55-independent-numeric-expected-v1", "NOT_APPROVED_OR_MAPPED", BASE, SOURCE_HASHES):
        die("frozen expected schema/source/five hashes changed")
    for f, h in SOURCE_HASHES.items():
        if not (QA / f).is_file() or digest(QA / f) != h: die("frozen source hash mismatch: " + f)
    c = json.loads((QA / "corpus.json").read_text(encoding="utf-8"))
    fields = ["year_number", "cutlet_name", "day_in_cutlet", "month_name", "day_in_month"]
    lim = c.get("limits", {})
    if c.get("expected_status") != "NOT_GENERATED" or c.get("fields") != fields: die("frozen corpus contract changed")
    if (lim.get("wall_seconds"), lim.get("process_group_memory_bytes"), lim.get("sequential"), lim.get("retries"), lim.get("first_timeout_or_oom")) != (WALL, LIMIT, True, 0, "STOP_REMAINDER_NOT_RUN"):
        die("frozen corpus execution policy changed")
    cases = e.get("cases", [])
    corpus = c.get("cases", [])
    pairs = lambda xs: [(x.get("id"), x.get("A"), x.get("T")) for x in xs]
    if len(cases) != 31 or len(corpus) != 31 or pairs(cases) != pairs(corpus): die("frozen 31-case order/pairs changed")
    if len({(x["A"], x["T"]) for x in cases}) != 31: die("duplicate frozen input pair")
    doc = (REPO / "docs/SOURCE_LANGUAGE_CATALOG.md").read_text(encoding="utf-8")
    cutlets, months = table(doc, "## ቆራጮች", 17), table(doc, "## ወራት", 47)
    if cutlets[8] != CUTLET8 or any(months[i] != n for i, n in MONTH_SENTINELS.items()): die("approved docs name sentinel mismatch")
    mapped = []
    for i, x in enumerate(cases, 1):
        v = x.get("indices")
        if x.get("id") != f"{i:02d}" or not isinstance(v, list) or len(v) != 5: die("invalid expected numeric record")
        if not isinstance(v[0], str) or not v[0].lstrip("-").isdigit() or any(type(n) is not int or n < 1 for n in v[1:]): die("invalid numeric field")
        y, ci, dc, mi, dm = v
        if not 1 <= ci <= 17 or not 1 <= mi <= 47: die("catalog index out of range")
        mapped.append({"id": x["id"], "A": x["A"], "T": x["T"], "indices": v,
                       "fields": [y, cutlets[ci], str(dc), months[mi], str(dm)]})
    return {"schema": "post55-approved-doc-five-field-v1", "numeric_source_sha": BASE,
            "archive_sha256": ARCHIVE_SHA256, "expected_numeric_sha256": EXPECTED_SHA256,
            "source_sha256": SOURCE_HASHES, "docs_path": "docs/SOURCE_LANGUAGE_CATALOG.md",
            "docs_blob": DOCS_BLOB, "catalog_code_blob": CATALOG_CODE_BLOB,
            "fields": fields, "cases": mapped}

def wait_empty(cg):
    end = time.monotonic() + 10
    while ev(cg / "cgroup.events").get("populated", 0):
        if time.monotonic() >= end: die("cgroup failed to empty")
        time.sleep(.02)

def bounded(parent, label, argv, user, out, deadline=WALL):
    cg = parent / label; cg.mkdir(); proc = None; start = time.monotonic(); rec = {"case": label, "deadline_seconds": deadline}
    try:
        for k, v in (("memory.max", LIMIT), ("memory.swap.max", 0), ("memory.oom.group", 1)):
            write(cg / k, v)
            if read(cg / k) != str(v): die("cgroup readback mismatch: " + k)
            rec[k] = read(cg / k)
        before = ev(cg / "memory.events")
        def enter():
            os.setsid(); write(cg / "cgroup.procs", os.getpid())
            os.initgroups(user.pw_name, user.pw_gid); os.setgid(user.pw_gid); os.setuid(user.pw_uid)
        env = {"PATH": "/usr/bin:/bin", "HOME": user.pw_dir, "LANG": "C.UTF-8"}
        with (out / (label + ".stdout")).open("wb") as so, (out / (label + ".stderr")).open("wb") as se:
            proc = subprocess.Popen(argv, cwd=REPO, env=env, stdout=so, stderr=se, preexec_fn=enter)
            timed = False
            try: proc.wait(timeout=max(.001, deadline - (time.monotonic() - start)))
            except subprocess.TimeoutExpired: timed = True
            orphan = not timed and ev(cg / "cgroup.events").get("populated", 0) != 0
            write(cg / "cgroup.kill", 1); proc.wait(timeout=10)
        wait_empty(cg)
        after = ev(cg / "memory.events"); delta = {k: v - before.get(k, 0) for k, v in after.items()}
        peak = int(read(cg / "memory.peak")); oom = any(delta.get(k, 0) for k in ("oom", "oom_kill", "oom_group_kill"))
        rec.update(exit=proc.returncode, elapsed_seconds=round(time.monotonic() - start, 3), memory_peak=peak,
                   memory_events_before=before, memory_events_after=after, memory_events_delta=delta,
                   populated=0, orphan_after_parent=orphan)
        rec["status"] = "OOM" if oom else "TIMEOUT" if timed else "FAIL" if orphan or proc.returncode != 0 or peak > LIMIT else "PASS"
        print(json.dumps(rec, ensure_ascii=False), flush=True)
        return rec
    finally:
        write(cg / "cgroup.kill", 1)
        if proc is not None: proc.wait(timeout=10)
        wait_empty(cg); cg.rmdir()
        (out / (label + ".json")).write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def controls(parent, user, evidence):
    out = evidence / "cgroup-controls"; out.mkdir()
    pos = bounded(parent, "control-positive", [sys.executable, "-c", "print('positive')"], user, out)
    timeout_code = "import subprocess,sys,time; subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True); time.sleep(60)"
    tout = bounded(parent, "control-timeout", [sys.executable, "-c", timeout_code], user, out, 3)
    worker = "import time; b=bytearray(1280*1024*1024); b[::4096]=bytes([1])*(len(b)//4096); time.sleep(60)"
    oom_code = "import subprocess,sys; p=[subprocess.Popen([sys.executable,'-c',sys.argv[1]]) for _ in range(2)]; [x.wait() for x in p]"
    oom = bounded(parent, "control-aggregate-oom", [sys.executable, "-c", oom_code, worker], user, out)
    result = {"positive": pos["status"], "timeout": tout["status"], "aggregate_oom": oom["status"]}
    (evidence / "cgroup-control-summary.json").write_text(json.dumps(result, indent=2) + "\n")
    if [pos["status"], tout["status"], oom["status"]] != ["PASS", "TIMEOUT", "OOM"]: die("cgroup controls failed")
    print("POST55_CANDIDATE_CGROUP_CONTROLS_PASS memory.max=2147483648 swap=0 oom.group=1", flush=True)

def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--prepare":
        verify_repo(); m = expected_map(Path(sys.argv[2])); out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
        p = out / "expected-mapped.json"
        if p.exists(): die("refusing to overwrite expected-mapped.json")
        p.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"POST55_EXPECTED_NAME_MAP_PASS CASES=31 FIELDS=155 NUMERIC_SHA256={EXPECTED_SHA256} DOCS_BLOB={DOCS_BLOB}", flush=True)
        return
    if len(sys.argv) != 6 or os.geteuid() != 0:
        die("usage: bounded_candidate.py --prepare EXPECTED_JSON EVIDENCE_DIR | USER ABS_BIN EXPECTED_JSON EXPECTED_MAP EVIDENCE_DIR (candidate mode requires sudo)")
    runner, binary, ep, mp, evidence = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])
    user = pwd.getpwnam(runner)
    if user.pw_uid == 0 or not binary.is_absolute() or not binary.is_file() or not mp.is_file(): die("invalid runner, binary or expected map")
    verify_repo(); m = expected_map(ep)
    if json.loads(mp.read_text(encoding="utf-8")) != m: die("pre-candidate map differs from independent docs-only mapping")
    evidence.mkdir(parents=True, exist_ok=True); cases_dir = evidence / "cases"; cases_dir.mkdir(exist_ok=False)
    if "memory" not in read(CG / "cgroup.controllers").split(): die("cgroup-v2 memory controller unavailable")
    if "memory" not in read(CG / "cgroup.subtree_control").split(): write(CG / "cgroup.subtree_control", "+memory")
    parent = CG / ("post55-candidate-" + uuid.uuid4().hex); parent.mkdir(); done = []
    try:
        write(parent / "cgroup.subtree_control", "+memory"); controls(parent, user, evidence)
        for i, c in enumerate(m["cases"]):
            label = "candidate-" + c["id"]
            r = bounded(parent, label, [str(binary), c["A"], c["T"]], user, cases_dir)
            lines = (cases_dir / (label + ".stdout")).read_text(encoding="utf-8").splitlines()
            hits = [x.split("=", 1)[1] for x in lines if x.startswith("POST55_CANDIDATE_RESULT=")]
            actual = hits[0].split("|") if r["status"] == "PASS" and len(hits) == 1 else None
            if r["status"] != "PASS" or actual != c["fields"]:
                if r["status"] == "PASS": r["status"] = "MISMATCH"
                r.update(expected_fields=c["fields"], actual_fields=actual)
                (cases_dir / (label + ".json")).write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                (evidence / "incomplete.json").write_text(json.dumps({"completed": done, "failure": r,
                    "remaining_not_run": m["cases"][i+1:], "policy": "STOP_ON_FIRST_MISMATCH_TIMEOUT_OR_OOM_NO_RETRY"}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                die("candidate stopped at " + label + " status=" + r["status"])
            r.update(expected_fields=c["fields"], actual_fields=actual)
            (cases_dir / (label + ".json")).write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            done.append({"id": c["id"], "A": c["A"], "T": c["T"], "fields": actual, "status": "PASS",
                         "memory_peak": r["memory_peak"], "elapsed_seconds": r["elapsed_seconds"]})
        summary = {"status": "PASS", "cases": "31/31", "fields": "155/155", "expected_numeric_sha256": EXPECTED_SHA256,
                   "expected_mapped_sha256": digest(mp), "numeric_source_sha": BASE, "catalog_document_blob": DOCS_BLOB,
                   "catalog_code_blob": CATALOG_CODE_BLOB, "candidate_head": git("rev-parse", "HEAD"),
                   "comparison": "ALL_FIVE_PUBLIC_API_FIELDS_EXACT_UTF8", "name_mapping_source": "docs/SOURCE_LANGUAGE_CATALOG.md_ONLY",
                   "results": done}
        (evidence / "candidate-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("POST55_FULL_CANDIDATE_PASS CASES=31/31 FIELDS=155/155 NAMES=DOCS_ONLY", flush=True)
    finally:
        write(parent / "cgroup.kill", 1); wait_empty(parent); parent.rmdir()

if __name__ == "__main__": main()
