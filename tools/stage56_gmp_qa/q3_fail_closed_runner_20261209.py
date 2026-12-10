#!/usr/bin/env python3
"""Pembalut ujian Q3 terhad: penolakan, pemulihan, sempadan dan ketakmutasian."""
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
EXPECTED = "6439606714aa67975b1c923dda1f3fd75739dfbc4ba6a4151924a201a198dc47"
STRUCTURE_EXPECTED = "285a33347003387843b93aaa52f436275cd627120566020abcb25ded8a377da7"
HELPER = "76a66cbc77f8fb85a6c11ef4d863c36012888cfd"
Q3_PHP = "a8914c44d3e1e044f423921a1e581c3534591de8"
STAGE55 = "4cb96044cfb4fe5a244feca0a0e46ce935db3b5f"
B = "src/BigInt.php"
M = "src/Patches/MonthWeavingInterleaving56.php"
BEFORE = {
    B: "3ec9a816ed2c704998018abab36efa5a8e98d20c",
    M: "05a348188f1752c8f10699ea7b76ecd24ad44238",
}
AFTER = {
    B: "049bdf73242b24a51357da1ab832df6c92c69d83",
    M: "a522a7b18a48a711da4b1803aa75da86802255c0",
}


def wajib(ok, sebab):
    if not ok:
        raise RuntimeError("Q3_RUNNER_" + sebab)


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


def ukur(out, label, command, cwd, env):
    resource = out / (label + ".resource.txt")
    allocation = out / (label + ".allocation.txt")
    stdout = out / (label + ".stdout.txt")
    stderr = out / (label + ".stderr.txt")
    cmd = [
        "/usr/bin/time", "-v", "-o", str(resource),
        "timeout", "-k", "2s", "898s",
        "strace", "-f", "-qq", "-e", "trace=mmap,mremap,brk",
        "-o", str(allocation),
        "prlimit", "--as=536870912", "--cpu=900", "--fsize=16777216", "--",
        *command,
    ]
    with stdout.open("wb") as so, stderr.open("wb") as se:
        result = subprocess.run(cmd, cwd=cwd, env=env, stdout=so, stderr=se, timeout=905)
    wajib(result.returncode == 0 and stderr.stat().st_size == 0, label.upper() + "_EXIT")
    receipt = resource.read_text(encoding="utf-8")

    def metric(name):
        values = [line.strip()[len(name):].strip() for line in receipt.splitlines()
                  if line.strip().startswith(name)]
        wajib(len(values) == 1, label.upper() + "_METRIC")
        return values[0]

    cpu = float(metric("User time (seconds):")) + float(metric("System time (seconds):"))
    wall = metric("Elapsed (wall clock) time (h:mm:ss or m:ss):")
    wajib(re.fullmatch(r"(?:[0-9]+:)?[0-9]+:[0-9]+(?:\.[0-9]+)?", wall) is not None,
          label.upper() + "_WALL_FORMAT")
    elapsed = 0.0
    for part in wall.split(":"):
        elapsed = elapsed * 60 + float(part)
    rss = int(metric("Maximum resident set size (kbytes):"))
    wajib(0 <= cpu <= 900 and 0 <= elapsed <= 900 and 0 < rss <= 524288,
          label.upper() + "_LIMIT")
    wajib(0 < allocation.stat().st_size <= 64 * 1024**2, label.upper() + "_TRACE_SIZE")
    with allocation.open(encoding="utf-8", errors="strict") as f:
        enomem = sum("= -1 ENOMEM" in line for line in f)
    wajib(enomem == 0, label.upper() + "_ENOMEM")
    return {
        "exit": result.returncode,
        "cpu_s": cpu,
        "wall_s": elapsed,
        "rss_kib": rss,
        "address_space_bytes": 536870912,
        "enomem": enomem,
        "allocation_bytes": allocation.stat().st_size,
        "stdout_sha256": sha(stdout.read_bytes()),
        "stderr_bytes": stderr.stat().st_size,
    }


def main():
    wajib(len(sys.argv) == 6, "USAGE_PRODUCTION_INPUT_TWO_EXPECTED_OUTPUT")
    prod, inp, expected, structure_expected, out = map(lambda x: Path(x).resolve(), sys.argv[1:])
    qa = Path(__file__).resolve().parents[2]
    qhead = git(qa, "rev-parse", "HEAD").decode().strip()
    wajib(prod != qa and all(not out.is_relative_to(r) for r in (prod, qa)), "LOCATION")
    bersih(prod, PROD)
    bersih(qa, qhead)
    wajib(inp.stat().st_size <= 65536 and sha(inp.read_bytes()) == INPUT, "INPUT")
    wajib(expected.stat().st_size <= 65536 and sha(expected.read_bytes()) == EXPECTED, "EXPECTED")
    wajib(structure_expected.stat().st_size <= 262144 and sha(structure_expected.read_bytes()) == STRUCTURE_EXPECTED, "STRUCTURE_EXPECTED")
    helper = Path(__file__).with_name("provider_4999_5000_lifetime_pair_runner.py")
    q3php = Path(__file__).with_name("q3_fail_closed_20261209.php")
    stage55_source = prod / "tests/stage55_five_component_date.php"
    wajib(blob(helper.read_bytes()) == HELPER and blob(q3php.read_bytes()) == Q3_PHP, "QA_HARNESS")
    wajib(blob(stage55_source.read_bytes()) == STAGE55, "STAGE55_SOURCE")
    wajib(blob((qa / B).read_bytes()) == AFTER[B], "BIGINT_QA")
    sys.dont_write_bytecode = True
    from provider_4999_5000_lifetime_pair_runner import lifetime_patch
    out.mkdir(parents=True, exist_ok=False)
    work = out / "worktree"
    stage55 = work / "tests/stage55_five_component_date.php"
    tmp = out / "tmp"
    tmp.mkdir()
    report = {
        "project_id": "PC-BRANCH-PHP-MALAY",
        "production_head": PROD,
        "qa_head": qhead,
        "q3_php_blob": Q3_PHP,
        "stage55_blob": STAGE55,
        "helper_blob": HELPER,
        "input_sha256": INPUT,
        "expected_sha256": EXPECTED,
        "structure_expected_sha256": STRUCTURE_EXPECTED,
        "stage56_accepted": False,
        "q3_accepted": False,
    }
    created = False
    rc = 99
    try:
        git(prod, "worktree", "add", "--detach", str(work), PROD)
        created = True
        bersih(work, PROD)
        originals = {p: (work / p).read_bytes() for p in BEFORE}
        wajib(all(blob(originals[p]) == h for p, h in BEFORE.items()), "BEFORE")
        wajib(blob((work / "src/SourceLanguageCatalog.php").read_bytes()) == "e01ddb69525e866bad46b943189c3f5050750a03", "CATALOG_SOURCE")
        wajib(blob(stage55.read_bytes()) == STAGE55, "STAGE55_WORKTREE_SOURCE")
        modified = {B: (qa / B).read_bytes(), M: lifetime_patch(originals[M])}
        wajib(all(blob(modified[p]) == h for p, h in AFTER.items()), "AFTER")
        for path, raw in modified.items():
            (work / path).write_bytes(raw)
        wajib(set(git(work, "diff", "--name-only").decode().splitlines()) == set(AFTER), "DIFF_SCOPE")
        diff = out / "overlay.diff"
        diff.write_bytes(git(work, "diff", "--binary"))
        git(work, "apply", "--reverse", "--check", str(diff))
        wajib(not (work / "src").is_symlink() and
              not any(p.is_symlink() for p in (work / "src").rglob("*")), "SYMLINK")

        php = shutil.which("php")
        wajib(php is not None, "PHP")
        env = {
            "PATH": os.environ["PATH"],
            "LANG": "C",
            "LC_ALL": "C",
            "HOME": str(tmp),
            "TMPDIR": str(tmp),
        }
        version = subprocess.run(
            [php, "-r", 'echo PHP_VERSION,"|",PHP_INT_SIZE,"|",(int)extension_loaded("gmp");'],
            cwd=work, env=env, capture_output=True, check=True, timeout=15
        )
        wajib(version.stdout == b"8.3.37|8|0" and not version.stderr, "RUNTIME")
        report["php_version"] = "8.3.37"
        report["gmp_loaded"] = False

        with (out / "lint.txt").open("wb") as log:
            paths = [*sorted((work / "src").rglob("*.php")), stage55, q3php]
            for path in paths:
                subprocess.run(
                    [php, "-l", str(path)], cwd=work, env=env,
                    check=True, stdout=log, stderr=subprocess.STDOUT, timeout=30
                )
        report["linted_php_files"] = len(paths)

        q3_metrics = ukur(
            out, "q3",
            [php, "-d", "memory_limit=512M", "-d", "display_errors=stderr",
             str(q3php), str(work), str(inp), str(expected), str(structure_expected), str(out / "q3-report.json")],
            work, env
        )
        q3_text = (out / "q3.stdout.txt").read_text(encoding="utf-8").strip()
        q3_report = json.loads((out / "q3-report.json").read_text(encoding="utf-8"))
        wajib(q3_text ==
              "STAGE56_Q3_NEGATIVE_RECOVERY stage55_invalid=6 stage55_budgets=2 stage55_recoveries=1 provider_invalid=8 gate_invalid=3 patch22_mismatch=1 coordinate_bounds=2 rank_cases=5 rank_permutations=34 rank_endpoints=10 rank_bounds=10 cache_recovery=1 nonmutation=PASS status=PASS",
              "Q3_RECEIPT")
        structure_expected_json = json.loads(structure_expected.read_text(encoding="utf-8"))
        expected_seam = next(s for s in structure_expected_json["internal_seams"] if s["year"] == 5000)
        expected_stage55_record = expected_seam["records"][0]
        wajib(q3_report["stage55_expected_target"] == expected_stage55_record["target"] == -13335519 and
              q3_report["stage55_expected_gate_index"] == expected_seam["gate_index"] == -3 and
              q3_report["stage55_expected_tuple"] == expected_stage55_record["tuple"], "Q3_INDEPENDENT_TUPLE")
        wajib(q3_report["status"] == "Q3_FAIL_CLOSED_PASS" and
              q3_report["stage55_invalid"] == 6 and
              q3_report["stage55_budgets"] == 2 and
              q3_report["stage55_recoveries"] == 1 and
              q3_report["stage55_positive_targets"] == 0 and
              q3_report["provider_invalid_cases"] == 8 and
              q3_report["gate_invalid_cases"] == 3 and
              q3_report["patch22_mismatch"] == 1 and
              q3_report["patch22_provider_calls_after_mismatch"] == 0 and
              q3_report["coordinate_underflow"] == 1 and
              q3_report["coordinate_overflow"] == 1 and
              q3_report["rank_cases"] == 5 and
              q3_report["rank_permutations"] == 34 and
              q3_report["rank_endpoint_checks"] == 10 and
              q3_report["rank_bounds"] == 10 and
              q3_report["cache_failure_recovery"] == 1 and
              q3_report["cache_build_attempts"] == 2 and
              q3_report["cache_entries"] == 1 and
              q3_report["nonmutation"] is True and
              q3_report["oracle_loaded"] is False, "Q3_REPORT")
        report["q3"] = q3_metrics
        report["q3_report"] = q3_report
        report["overlay_before"] = BEFORE
        report["overlay_after"] = AFTER
        report["overlay_sha256"] = sha(diff.read_bytes())
        report["input_sha256_verified"] = sha(inp.read_bytes())
        report["expected_sha256_verified"] = sha(expected.read_bytes())
        shutil.copy2(expected, out / "q2-expected.json")
        shutil.copy2(structure_expected, out / "q2-structure.json")
        shutil.copy2(inp, out / "q2-input.json")
        git(work, "apply", "--reverse", str(diff))
        wajib(all((work / p).read_bytes() == raw for p, raw in originals.items()), "REVERSE_BYTES")
        bersih(work, PROD)
        git(prod, "worktree", "remove", str(work))
        created = False
        wajib(not work.exists(), "WORKTREE_REMAINS")
        report["overlay_reverse_exact"] = True
        report["status"] = "Q3_NEGATIVE_RECOVERY_PASS_NOT_STAGE56_ACCEPTANCE"
        rc = 0
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, KeyError, AssertionError) as exc:
        report["error"] = str(exc)
        rc = 99
    finally:
        try:
            if created:
                git(prod, "worktree", "remove", "--force", str(work))
            bersih(prod, PROD)
            bersih(qa, qhead)
            wajib(not work.exists(), "CLEANUP")
            shutil.rmtree(tmp, ignore_errors=True)
            report["cleanup"] = True
        except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
            report["cleanup_error"] = str(exc)
            rc = 99
        report["runner_exit"] = rc
        simpan(out / "provenance.json", report)
        (out / "exit.txt").write_text(str(rc) + "\n", encoding="utf-8")
        with (out / "SHA256SUMS").open("x", encoding="utf-8") as f:
            for path in sorted(out.iterdir()):
                if path.is_file() and path.name != "SHA256SUMS":
                    f.write(sha(path.read_bytes()) + "  " + path.name + "\n")
    return rc


if __name__ == "__main__":
    sys.exit(main())
