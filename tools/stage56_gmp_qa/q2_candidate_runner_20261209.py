#!/usr/bin/env python3
"""Pembalut calon Q2 sahaja; tiada oracle, ZIP mentah atau ulangan pasangan."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

PROD = "fcaf1674d2c4125b6794fd37312f68d11aa2a8dd"
INPUT = "ea0482d2c9777766f06e4fbf6c28d4de145cb1fa0e2ae9b822e2601fd314cb6e"
HELPER = "76a66cbc77f8fb85a6c11ef4d863c36012888cfd"
CANDIDATE = "db1b4d56a01c741ea27e03fca04e833d7d41800a"
B = "src/BigInt.php"
M = "src/Patches/MonthWeavingInterleaving56.php"
BEFORE = {B: "3ec9a816ed2c704998018abab36efa5a8e98d20c",
          M: "05a348188f1752c8f10699ea7b76ecd24ad44238"}
AFTER = {B: "049bdf73242b24a51357da1ab832df6c92c69d83",
         M: "a522a7b18a48a711da4b1803aa75da86802255c0"}


def wajib(ok, sebab):
    if not ok:
        raise RuntimeError("Q2_RUNNER_" + sebab)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], timeout=60)


def bersih(root, head):
    wajib(git(root, "rev-parse", "HEAD").decode().strip() == head, "HEAD")
    wajib(not git(root, "status", "--porcelain", "--untracked-files=all"), "DIRTY")


def simpan(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def main():
    wajib(len(sys.argv) == 4, "USAGE_PRODUCTION_INPUT_OUTPUT")
    prod, inp, out = map(lambda x: Path(x).resolve(), sys.argv[1:])
    qa = Path(__file__).resolve().parents[2]
    qhead = git(qa, "rev-parse", "HEAD").decode().strip()
    wajib(prod != qa and all(not out.is_relative_to(r) for r in (prod, qa)), "LOCATION")
    bersih(prod, PROD)
    bersih(qa, qhead)
    wajib(inp.stat().st_size <= 65536 and sha(inp.read_bytes()) == INPUT, "INPUT")
    helper = Path(__file__).with_name("provider_4999_5000_lifetime_pair_runner.py")
    candidate = Path(__file__).with_name("q2_candidate_20261208.php")
    wajib(blob(helper.read_bytes()) == HELPER and blob(candidate.read_bytes()) == CANDIDATE, "HARNESS")
    sys.dont_write_bytecode = True
    from provider_4999_5000_lifetime_pair_runner import lifetime_patch
    out.mkdir(parents=True, exist_ok=False)
    work, isolated = out / "worktree", out / "calon"
    report = {"project_id": "PC-BRANCH-PHP-MALAY", "production_head": PROD,
              "qa_head": qhead, "candidate_blob": CANDIDATE, "input_sha256": INPUT,
              "stage56_accepted": False, "q2_accepted": False}
    rc = 99
    created = False
    try:
        git(prod, "worktree", "add", "--detach", str(work), PROD)
        created = True
        bersih(work, PROD)
        originals = {p: (work / p).read_bytes() for p in BEFORE}
        wajib(all(blob(originals[p]) == h for p, h in BEFORE.items()), "BEFORE")
        modified = {B: (qa / B).read_bytes(), M: lifetime_patch(originals[M])}
        wajib(all(blob(modified[p]) == h for p, h in AFTER.items()), "AFTER")
        for p, raw in modified.items():
            (work / p).write_bytes(raw)
        wajib(set(git(work, "diff", "--name-only").decode().splitlines()) == set(AFTER), "DIFF_SCOPE")
        diff = out / "overlay.diff"
        diff.write_bytes(git(work, "diff", "--binary"))
        git(work, "apply", "--reverse", "--check", str(diff))
        isolated.mkdir()
        wajib(not (work / "src").is_symlink() and not any(p.is_symlink() for p in (work / "src").rglob("*")), "SYMLINK")
        shutil.copytree(work / "src", isolated / "src")
        shutil.copyfile(candidate, isolated / "candidate.php")
        shutil.copyfile(inp, isolated / "input.json")
        git(work, "apply", "--reverse", str(diff))
        wajib(all((work / p).read_bytes() == raw for p, raw in originals.items()), "REVERSE_BYTES")
        bersih(work, PROD)
        git(prod, "worktree", "remove", str(work))
        created = False
        report["overlay_reverse_exact"] = True
        report["overlay_before"] = BEFORE
        report["overlay_after"] = AFTER
        report["overlay_sha256"] = sha(diff.read_bytes())
        php = shutil.which("php")
        wajib(php is not None, "PHP")
        env = {"PATH": os.environ["PATH"], "LANG": "C", "LC_ALL": "C",
               "HOME": str(isolated), "TMPDIR": str(isolated)}
        def run(args, **kw):
            return subprocess.run(args, cwd=isolated, env=env, **kw)
        version = run([php, "-r", 'echo PHP_VERSION,"|",PHP_INT_SIZE,"|",(int)extension_loaded("gmp");'],
                      capture_output=True, check=True, timeout=15)
        wajib(version.stdout == b"8.3.37|8|0" and not version.stderr, "RUNTIME")
        with (out / "lint.txt").open("wb") as log:
            for path in [isolated / "candidate.php", *sorted((isolated / "src").rglob("*.php"))]:
                run([php, "-l", str(path)], check=True, stdout=log, stderr=subprocess.STDOUT, timeout=30)
        cmd = ["/usr/bin/time", "-v", "-o", str(out / "resource.txt"),
               "timeout", "-k", "2s", "898s", "strace", "-f", "-qq",
               "-e", "trace=mmap,mremap,brk", "-o", str(out / "allocation.txt"),
               "prlimit", "--as=536870912",
               "--cpu=900", "--fsize=16777216", "--", php, "-d", "memory_limit=512M",
               str(isolated / "candidate.php"), str(isolated), str(isolated / "input.json"),
               str(out / "actual.json")]
        with (out / "stdout.txt").open("wb") as so, (out / "stderr.txt").open("wb") as se:
            rc = run(cmd, stdout=so, stderr=se, timeout=905).returncode
        report["process_exit"] = rc
        wajib(rc == 0 and (out / "stderr.txt").stat().st_size == 0, "PROCESS")
        receipt = (out / "resource.txt").read_text(encoding="utf-8")
        def metric(label):
            matches = [line.strip()[len(label):].strip() for line in receipt.splitlines()
                       if line.strip().startswith(label)]
            wajib(len(matches) == 1, "RESOURCE_METRIC")
            return matches[0]
        cpu = float(metric("User time (seconds):")) + float(metric("System time (seconds):"))
        wall = metric("Elapsed (wall clock) time (h:mm:ss or m:ss):")
        wajib(re.fullmatch(r"(?:[0-9]+:)?[0-9]+:[0-9]+(?:\.[0-9]+)?", wall) is not None, "WALL_FORMAT")
        elapsed = 0.0
        for part in wall.split(":"):
            elapsed = elapsed * 60 + float(part)
        rss = int(metric("Maximum resident set size (kbytes):"))
        trace = out / "allocation.txt"
        wajib(0 < trace.stat().st_size <= 64 * 1024**2, "TRACE_SIZE")
        with trace.open(encoding="utf-8", errors="strict") as f:
            enomem = sum("= -1 ENOMEM" in line for line in f)
        report["resource"] = {"cpu_s": cpu, "wall_s": elapsed, "rss_kib": rss,
                              "address_space_bytes": 536870912, "enomem": enomem}
        wajib(0 <= cpu <= 900 and 0 <= elapsed <= 900 and 0 < rss <= 524288
              and enomem == 0, "RESOURCE_LIMIT")
        raw = (out / "actual.json").read_bytes()
        wajib(len(raw) <= 2 * 1024**2, "ACTUAL_SIZE")
        actual = json.loads(raw)
        wajib(actual["status"] == "Q2_CANDIDATE_ONLY_NOT_ACCEPTANCE" and
              actual["builds"] == {"4999": 1, "5000": 1, "5001": 1} and
              len(actual["records"]) == 9, "COVERAGE")
        wajib(sha((isolated / "input.json").read_bytes()) == INPUT and
              blob((isolated / "candidate.php").read_bytes()) == CANDIDATE and
              all(blob((isolated / p).read_bytes()) == h for p, h in AFTER.items()), "POST_PINS")
        report["actual_sha256"] = sha(raw)
        report["internal_seams"] = len(actual["internal_seams"])
        report["status"] = "CALON_SELESAI_AUDIT_BEBAS_DIPERLUKAN"
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, KeyError) as exc:
        report["error"] = str(exc)
        rc = 99
    finally:
        try:
            if created:
                git(prod, "worktree", "remove", "--force", str(work))
            if isolated.exists():
                shutil.rmtree(isolated)
            bersih(prod, PROD)
            bersih(qa, qhead)
            wajib(not work.exists() and not isolated.exists(), "CLEANUP")
            report["cleanup"] = True
        except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
            report["cleanup_error"] = str(exc)
            rc = 99
        report["runner_exit"] = rc
        simpan(out / "provenance.json", report)
        (out / "exit.txt").write_text(str(rc) + "\n")
        with (out / "SHA256SUMS").open("x", encoding="utf-8") as f:
            for p in sorted(out.iterdir()):
                if p.is_file() and p.name != "SHA256SUMS":
                    f.write(sha(p.read_bytes()) + "  " + p.name + "\n")
    return rc


if __name__ == "__main__":
    sys.exit(main())
