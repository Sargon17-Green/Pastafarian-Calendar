#!/usr/bin/env python3
"""Isolated INT02 maximum legal-year Native count gate (Linux/GnuCOBOL).

Run from the repository root:
  python3 test/int02_max_year_count_native.py --head "$(git rev-parse HEAD)" --evidence /absolute/new/directory
Use --generate-only for oracle/generator checks without Native acceptance.
No production edits, no historical gate reruns, no Actions dispatch.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import signal
import subprocess
import sys
import time

LOCK = {
    "src/big_integer.cob": "982c1f266a18c2bcaba79b994177a93750f27bfa",
    "src/calendar_weaving_count.cob": "0f6dcf3aac8b53f261ed0449900987a63cbe12ad",
    "test/int02_weaving_forward_insertion_oracle.py": "6e4de7bbdb4839290d6b1a87b047fa95dc223292",
}
DIGEST = "c753a38d7b6df8d65d41ef6ba02d8cd61c43d9221903d27c0d742c45dcf81cc2"
LIMIT = 2_000_000
BRANCH = "COBOL+简体中文"

DRIVER = r"""
>>SOURCE FORMAT FREE
identification division.
program-id. INT02-MAX-YEAR-COUNT.
data division.
working-storage section.
01 months binary-short unsigned value 47.
01 lengths.
   05 len occurs 47 times binary-short unsigned.
01 saved-lengths pic x(94).
01 handles.
   02 h occurs 8 times.
      03 h-sign pic s9(4) comp-5.
      03 h-chunks pic 9(18) comp-5.
      03 h-head usage pointer.
      03 h-tail usage pointer.
01 saved-result.
   05 saved-sign pic s9(4) comp-5.
   05 saved-chunks pic 9(18) comp-5.
   05 saved-head usage pointer.
   05 saved-tail usage pointer.
01 svc-op pic x(16).
01 svc-text pic x(8192).
01 svc-len pic 9(18) comp-5.
01 svc-cmp pic s9(4) comp-5.
01 svc-status pic 9(4) comp-5.
01 actual-status binary-short unsigned.
01 baseline pic 9(18) comp-5.
01 arena-baseline pic 9(18) comp-5.
01 total-baseline pic 9(18) comp-5.
01 digit-table.
   05 chunk-value occurs 1054 times pic 9(9).
01 idx binary-long signed.
01 phase-name pic x(24).
01 clock-before pic 9(8).
01 clock-after pic 9(8).
01 start-cs binary-long signed.
01 end-cs binary-long signed.
01 elapsed-cs binary-long signed.
procedure division.
main.
    initialize lengths handles
    perform varying idx from 1 by 1 until idx > 47
        if idx <= 44 move 123 to len(idx)
        else move 122 to len(idx) end-if
    end-perform
    move lengths to saved-lengths
    move "baseline" to phase-name
    move "HEAP-CHUNK-LIVE" to svc-op perform query-service
    move svc-len to baseline
    move "HEAP-ARENA-LIVE" to svc-op perform query-service
    move svc-len to arena-baseline
    move "HEAP-LIVE" to svc-op perform query-service
    move svc-len to total-baseline
    move "HEAP-PEAK-RESET" to svc-op perform query-service
    move "native-count" to phase-name
    move 65535 to actual-status
    accept clock-before from time
    call "CALENDAR-WEAVING-COUNT" using months lengths
        h(1) actual-status
    accept clock-after from time
    compute start-cs = function numval(clock-before(1:2)) * 360000
        + function numval(clock-before(3:2)) * 6000
        + function numval(clock-before(5:2)) * 100
        + function numval(clock-before(7:2))
    compute end-cs = function numval(clock-after(1:2)) * 360000
        + function numval(clock-after(3:2)) * 6000
        + function numval(clock-after(5:2)) * 100
        + function numval(clock-after(7:2))
    compute elapsed-cs = end-cs - start-cs
    if elapsed-cs < 0 add 8640000 to elapsed-cs end-if
    display "COUNT_WALL_CENTISECONDS=" elapsed-cs
    if actual-status not = 0 or months not = 47
        or lengths not = saved-lengths or h-sign(1) not = 1
        or h-chunks(1) not = 1054 or h-head(1) = null
        or h-tail(1) = null perform fail-test end-if
    move "HEAP-PEAK" to svc-op perform query-service
    display "COUNT_PEAK_TOTAL_ALLOCATIONS=" svc-len
    if svc-len > 2000000 perform fail-test end-if
    move "HEAP-CHUNK-LIVE" to svc-op perform query-service
    if svc-len not = baseline + 1054 perform fail-test end-if
    move "HEAP-ARENA-LIVE" to svc-op perform query-service
    if svc-len not = arena-baseline perform fail-test end-if
    move h(1) to saved-result
    move "expected-handle" to phase-name
@CHUNKS@
    *> Start with the most significant chunk, then Horner in base 1e9.
    *> MUL-SMALL-N rejects 1e9; use full MUL with a two-chunk constant.
    move "1000000000" to svc-text move 10 to svc-len
    move "INIT-TEXT" to svc-op
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        h(7) h(7) h(3) h(8) svc-cmp svc-status
    perform service-ok
    move chunk-value(1054) to svc-text move 9 to svc-len
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        h(7) h(7) h(2) h(8) svc-cmp svc-status
    perform service-ok
    perform varying idx from 1053 by -1 until idx < 1
        move "MUL" to svc-op
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            h(2) h(3) h(4) h(8) svc-cmp svc-status
        perform service-ok
        move "FREE-A" to svc-op
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            h(2) h(7) h(7) h(8) svc-cmp svc-status
        perform service-ok
        move chunk-value(idx) to svc-text move 9 to svc-len
        move "INIT-TEXT" to svc-op
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            h(7) h(7) h(5) h(8) svc-cmp svc-status
        perform service-ok
        move "ADD" to svc-op
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            h(4) h(5) h(2) h(8) svc-cmp svc-status
        perform service-ok
        move "FREE-A" to svc-op
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            h(4) h(7) h(7) h(8) svc-cmp svc-status
        perform service-ok
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            h(5) h(7) h(7) h(8) svc-cmp svc-status
        perform service-ok
    end-perform
    move "exact-compare" to phase-name
    if h-chunks(2) not = 1054 or h-sign(2) not = 1
        or h-head(2) = h-head(1) or h-tail(2) = h-tail(1)
        perform fail-test end-if
    move "CMP" to svc-op
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        h(1) h(2) h(7) h(8) svc-cmp svc-status
    perform service-ok
    if svc-cmp not = 0 or h(1) not = saved-result
        perform fail-test end-if
    move "cleanup" to phase-name
    move "FREE-A" to svc-op
    perform varying idx from 1 by 1 until idx > 3
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            h(idx) h(7) h(7) h(8) svc-cmp svc-status
        perform service-ok
        if h-sign(idx) not = 0 or h-chunks(idx) not = 0
            or h-head(idx) not = null or h-tail(idx) not = null
            perform fail-test end-if
    end-perform
    move "HEAP-CHUNK-LIVE" to svc-op perform query-service
    if svc-len not = baseline perform fail-test end-if
    move "HEAP-ARENA-LIVE" to svc-op perform query-service
    if svc-len not = arena-baseline perform fail-test end-if
    move "HEAP-LIVE" to svc-op perform query-service
    if svc-len not = total-baseline perform fail-test end-if
    display "MAX_YEAR_COUNT_NATIVE_PASS chunks=1054 exact=1 cleanup=1"
    move 0 to return-code stop run.
query-service.
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        h(7) h(7) h(7) h(8) svc-cmp svc-status
    perform service-ok.
service-ok.
    if svc-status not = 0 perform fail-test end-if.
fail-test.
    display "FAIL phase=" phase-name " status=" actual-status
        " service=" svc-status " op=" svc-op " len=" svc-len
    move 1 to return-code stop run.
end program INT02-MAX-YEAR-COUNT.
""".lstrip()

def git(*args):
    return subprocess.check_output(["git", *args], text=True, timeout=15).strip()

def limit_memory():
    cap = 4 * 1024**3
    resource.setrlimit(resource.RLIMIT_AS, (cap, cap))

def run_logged(args, dest, timeout, bounded=False):
    started = time.monotonic()
    with dest.open("wb") as out:
        try:
            with subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT,
                                  start_new_session=True,
                                  preexec_fn=limit_memory if bounded else None) as proc:
                try:
                    code = proc.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    proc.wait(timeout=10)
                    out.write(b"\nWATCHDOG_TIMEOUT\n")
                    code = 124
        except OSError as exc:
            out.write((str(exc)+"\n").encode("utf-8"))
            code = 127
    print(f"{dest.name} exit={code} wall_seconds={time.monotonic()-started:.3f}", flush=True)
    if code:
        raise RuntimeError(f"{dest.name}: exit {code}")

def generate(oracle):
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    chunks = oracle["base_1e9_little_endian"]
    if (oracle["verdict"] != "FORWARD_INSERTION_ORACLE_ONLY_NOT_NATIVE"
            or oracle["literal_checks"] != 120
            or oracle["lengths"] != [123]*44+[122]*3
            or oracle["digits"] != 9478 or oracle["wide_digits"] != 248
            or oracle["decimal_sha256"] != DIGEST
            or len(chunks) != 1054 or chunks[-1] == 0
            or any(type(c) is not int or not 0 <= c < 10**9 for c in chunks)):
        raise ValueError("oracle contract mismatch")
    value = 0
    for chunk in reversed(chunks):
        value = value*10**9+chunk
    if hashlib.sha256(str(value).encode("ascii")).hexdigest() != DIGEST:
        raise ValueError("oracle chunk reconstruction mismatch")
    lines = "\n".join(f'    move {c} to chunk-value({i})'
                      for i,c in enumerate(chunks,1))
    if DRIVER.count("@CHUNKS@") != 1:
        raise ValueError("template anchor mismatch")
    return DRIVER.replace("@CHUNKS@", lines)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--head", required=True)
    p.add_argument("--evidence", required=True, type=Path)
    p.add_argument("--generate-only", action="store_true")
    a = p.parse_args()
    if not re.fullmatch("[0-9a-f]{40}", a.head):
        p.error("--head must be a full 40-character SHA")
    dest = a.evidence.resolve()
    dest.mkdir(parents=True, exist_ok=False)
    result = {"head": a.head, "project": "PC-BRANCH-COBOL-SIMPLIFIED-CHINESE",
              "verdict": "NOT_ACCEPTED"}
    try:
        branch = git("branch", "--show-current")
        exact_ci_ref = (not branch and os.environ.get("GITHUB_REF") == "refs/heads/"+BRANCH
                        and os.environ.get("GITHUB_SHA") == a.head)
        if git("rev-parse", "HEAD") != a.head or not (branch == BRANCH or exact_ci_ref):
            raise RuntimeError("wrong HEAD or branch")
        for path, sha in LOCK.items():
            if git("rev-parse", f"HEAD:{path}") != sha or git("hash-object", path) != sha:
                raise RuntimeError(f"source lock mismatch: {path}")
        runner = Path(__file__).resolve()
        rel = str(runner.relative_to(Path.cwd().resolve()))
        if git("rev-parse", f"HEAD:{rel}") != git("hash-object", rel):
            raise RuntimeError("runner not source-fresh")
        result["source_lock"] = LOCK
        result["runner_blob"] = git("hash-object", rel)
        oracle_path = dest / "oracle.json"
        run_logged([sys.executable, "test/int02_weaving_forward_insertion_oracle.py"],
                   oracle_path, 60)
        driver = dest / "max-year-count.cob"
        driver.write_text(generate(json.loads(oracle_path.read_text())), encoding="ascii")
        result["driver_sha256"] = hashlib.sha256(driver.read_bytes()).hexdigest()
        if a.generate_only:
            result["verdict"] = "ORACLE_GENERATOR_ONLY_NOT_NATIVE"
            return
        exe = dest / "max-year-count"
        run_logged(["cobc", "-V"], dest/"toolchain.log", 15)
        run_logged(["cobc", "-std=default", "-free", "-Wall", "-Wextra",
                    "-Wno-terminator", "-Wstrict-typing", "-Wcall-params",
                    "-Wlinkage", "-Wtruncate", "-Werror", "-x", "-o", str(exe),
                    str(driver), "src/calendar_weaving_count.cob", "src/big_integer.cob"],
                   dest/"compile.log", 180, True)
        result["strict_compile"] = "PASS"
        started = time.monotonic()
        run_logged(["/usr/bin/time", "-v", str(exe)], dest/"native.log", 950, True)
        result["process_wall_seconds"] = time.monotonic()-started
        log = (dest/"native.log").read_text()
        peaks = re.findall(r"^COUNT_PEAK_TOTAL_ALLOCATIONS=\s*(\d+)\s*$", log, re.M)
        timing = re.findall(r"^COUNT_WALL_CENTISECONDS=\s*\+?(\d+)\s*$", log, re.M)
        if (len(peaks) != 1 or not 1054 <= int(peaks[0]) <= LIMIT
                or len(timing) != 1
                or log.count("MAX_YEAR_COUNT_NATIVE_PASS chunks=1054 exact=1 cleanup=1") != 1):
            raise RuntimeError("missing or invalid Native evidence")
        result.update(count_wall_centiseconds=int(timing[0]),
                      peak_total_allocations_upper_bound=int(peaks[0]),
                      verdict="PASS_TARGETED_MAX_YEAR_COUNT_ONLY")
    finally:
        (dest/"result.json").write_text(json.dumps(result, indent=2)+"\n")
        (dest/"SHA256SUMS").write_text("".join(
            f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n"
            for f in sorted(dest.iterdir()) if f.is_file() and f.name != "SHA256SUMS"))
        print(json.dumps(result), flush=True)

if __name__ == "__main__":
    main()
