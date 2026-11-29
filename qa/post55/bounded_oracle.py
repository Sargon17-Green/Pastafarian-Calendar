#!/usr/bin/env python3
"""Root supervisor on disposable Linux CI; unprivileged children, no candidate."""
import hashlib
import json
import os
from pathlib import Path
import pwd
import subprocess
import sys
import time
import uuid

LIMIT = 2147483648
WALL = 120
ROOT = Path("/sys/fs/cgroup")
REPO = Path(__file__).resolve().parents[2]
QA = REPO / "qa/post55"

def read(p):
    return p.read_text().strip()

def write(p, value):
    p.write_text(str(value) + "\n")

def counts(p):
    return {k: int(v) for k, v in (line.split() for line in read(p).splitlines())}

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    if os.geteuid() != 0 or len(sys.argv) != 4:
        raise RuntimeError("usage: sudo python3 bounded_oracle.py RUNNER_USER ABS_NODE EVIDENCE_DIR")
    user = pwd.getpwnam(sys.argv[1])
    node = Path(sys.argv[2])
    out = Path(sys.argv[3]).resolve()
    if user.pw_uid == 0 or not node.is_absolute():
        raise RuntimeError("unprivileged runner and absolute node required")
    out.mkdir(parents=True, exist_ok=False)
    if "memory" not in read(ROOT / "cgroup.controllers").split():
        raise RuntimeError("cgroup v2 memory controller unavailable")
    if "memory" not in read(ROOT / "cgroup.subtree_control").split():
        write(ROOT / "cgroup.subtree_control", "+memory")
    parent = ROOT / ("post55-" + uuid.uuid4().hex)
    parent.mkdir()
    def run(label, argv, deadline=WALL):
        cg = parent / label
        cg.mkdir()
        proc = None
        started = time.monotonic()
        record = {"case": label, "deadline_seconds": deadline}
        try:
            for key, value in [("memory.max", LIMIT), ("memory.swap.max", 0), ("memory.oom.group", 1)]:
                write(cg / key, value)
                if read(cg / key) != str(value):
                    raise RuntimeError("limit readback mismatch: " + key)
                record[key] = read(cg / key)
            before = counts(cg / "memory.events")
            # Attach before exec (and before dropping root); all descendants inherit.
            def enter():
                os.setsid()
                write(cg / "cgroup.procs", os.getpid())
                os.initgroups(user.pw_name, user.pw_gid)
                os.setgid(user.pw_gid)
                os.setuid(user.pw_uid)
            env = {"PATH": "/usr/bin:/bin", "HOME": user.pw_dir, "LANG": "C.UTF-8"}
            timed_out = False
            orphan = False
            with (out / (label + ".stdout")).open("wb") as stdout, (out / (label + ".stderr")).open("wb") as stderr:
                proc = subprocess.Popen(argv, cwd=REPO, env=env, stdout=stdout,
                                        stderr=stderr, preexec_fn=enter)
                try:
                    proc.wait(timeout=max(0.001, deadline - (time.monotonic() - started)))
                except subprocess.TimeoutExpired:
                    timed_out = True
                orphan = not timed_out and counts(cg / "cgroup.events")["populated"] != 0
                # Kill the entire cgroup, including descendants in another session.
                write(cg / "cgroup.kill", 1)
                proc.wait(timeout=10)
            end = time.monotonic() + 10
            while counts(cg / "cgroup.events")["populated"]:
                if time.monotonic() >= end:
                    raise RuntimeError("cgroup failed to empty")
                time.sleep(0.02)
            after = counts(cg / "memory.events")
            delta = {k: v - before.get(k, 0) for k, v in after.items()}
            record.update(exit=proc.returncode, elapsed_seconds=round(time.monotonic()-started, 3),
                          memory_peak=int(read(cg / "memory.peak")), memory_events_before=before,
                          memory_events_after=after, memory_events_delta=delta, populated=0,
                          orphan_after_parent=orphan)
            oom = delta.get("oom_kill", 0) > 0
            record["status"] = ("OOM" if oom else "TIMEOUT" if timed_out else
                                "FAIL" if orphan or proc.returncode != 0 else "PASS")
            print(json.dumps(record), flush=True)
            return record
        finally:
            try:
                write(cg / "cgroup.kill", 1)
                if proc is not None:
                    proc.wait(timeout=10)
                end = time.monotonic() + 10
                while counts(cg / "cgroup.events")["populated"]:
                    if time.monotonic() >= end:
                        raise RuntimeError("cleanup failed")
                    time.sleep(0.02)
                cg.rmdir()
            finally:
                (out / (label + ".json")).write_text(json.dumps(record, indent=2) + "\n")
    try:
        write(parent / "cgroup.subtree_control", "+memory")
        positive = run("control-positive", [sys.executable, "-c", "print('positive')"])
        # Child creates a new session: process-group-only kill would miss it.
        timeout = run("control-timeout", [sys.executable, "-c",
            "import subprocess,sys,time; subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True); time.sleep(60)"], 3)
        # Two distinct processes below 2 GiB individually; aggregate exceeds it.
        worker = "import time; b=bytearray(1280*1024*1024); b[::4096]=bytes([1])*(len(b)//4096); time.sleep(60)"
        oom = run("control-aggregate-oom", [sys.executable, "-c",
            "import subprocess,sys; p=[subprocess.Popen([sys.executable,'-c',sys.argv[1]]) for _ in range(2)]; [x.wait() for x in p]", worker])
        if [positive["status"], timeout["status"], oom["status"]] != ["PASS", "TIMEOUT", "OOM"]:
            raise RuntimeError("negative/positive control mismatch")
        print("POST55_CGROUP_CONTROLS_PASS limit=2147483648 swap=0 timeout=3s aggregate_oom=1", flush=True)
        corpus = json.loads((QA / "corpus.json").read_text())
        cases = corpus["cases"]
        if len(cases) != 31 or len({(c["A"], c["T"]) for c in cases}) != 31 or [c["id"] for c in cases] != [f"{i:02}" for i in range(1,32)]:
            raise RuntimeError("frozen corpus shape mismatch")
        if corpus["limits"]["wall_seconds"] != WALL or corpus["limits"]["process_group_memory_bytes"] != LIMIT or corpus["limits"]["retries"] != 0:
            raise RuntimeError("corpus limits mismatch")
        js = """const {sauce}=require('./qa/post55/phase_oracle.js');
const {partialDate,selection}=require('./qa/post55/partial_date_oracle.js');
const {dateIndices}=require('./qa/post55/date_oracle.js');
console.log(JSON.stringify(dateIndices(sauce,partialDate,selection,BigInt(process.argv[1]),BigInt(process.argv[2]))));"""
        results = []
        for i, c in enumerate(cases):
            label = "oracle-" + c["id"]
            rec = run(label, [str(node), "-e", js, "--", c["A"], c["T"]])
            if rec["status"] != "PASS":
                (out / "incomplete.json").write_text(json.dumps({"completed":results,"failure":rec,"remaining_not_run":cases[i+1:]}, indent=2) + "\n")
                print((out / (label + ".stderr")).read_text()[-4000:], file=sys.stderr, flush=True)
                raise RuntimeError("oracle stopped at " + label)
            lines = (out / (label + ".stdout")).read_text().splitlines()
            got = json.loads(lines[-1])
            if not isinstance(got,list) or len(got)!=5 or not isinstance(got[0],str) or any(type(v) is not int or v<1 for v in got[1:]) or got[1]>17 or got[3]>47:
                raise RuntimeError("invalid numeric oracle shape")
            results.append({**c,"indices":got})
        freeze = {"schema":"post55-independent-numeric-expected-v1","catalog_names":"NOT_APPROVED_OR_MAPPED",
                  "source_sha":subprocess.check_output(["git","-c","safe.directory="+str(REPO),"rev-parse","HEAD"],cwd=REPO,text=True).strip(),
                  "source_sha256":{p:digest(QA/p) for p in ["corpus.json","phase_oracle.js","partial_date_oracle.js","date_oracle.js","bounded_oracle.py"]},
                  "cases":results}
        target=out / "expected-numeric.json"
        with target.open("x") as f:
            json.dump(freeze,f,ensure_ascii=False,indent=2)
            f.write("\n")
        (out / "expected-numeric.sha256").write_text(digest(target)+"  expected-numeric.json\n")
        print("POST55_NUMERIC_FREEZE_PASS CASES=31/31 FIELDS=155/155 SHA256="+digest(target),flush=True)
    finally:
        parent.rmdir()

if __name__ == "__main__":
    main()
