#!/usr/bin/env python3
"""PC-BRANCH-PHP-MALAY: single-year QA-only syscall witness, NOT acceptance.

Use existing pinned no-profile harness and unchanged prlimit/time command.
Tracer runs OUTSIDE tracee limits; stop at syscall exit, read /proc while stopped.
Linux x86_64 only; no application profiling, no source/algorithm edits.
A syscall witness cannot by itself identify the PHP caller or prove a repair.
"""
import ctypes
import importlib.util
import json
import os
from pathlib import Path
import signal
import struct
import subprocess
import sys
import tempfile
import time

BASE_BLOB = "a53e1372b56f28772688b61e8a4251d00ce4cc52"
MAX_EVENTS = 64
TRACEME, SYSCALL, SETOPTIONS, GETINFO = 0, 24, 0x4200, 0x420e
OPTIONS = 0x1 | 0x10 | 0x100000  # TRACESYSGOOD, TRACEEXEC, EXITKILL
ARCH = 0xc000003e
NAMES = {9:"mmap", 12:"brk", 25:"mremap"}
libc = ctypes.CDLL(None, use_errno=True)
libc.ptrace.argtypes = [ctypes.c_uint, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p]
libc.ptrace.restype = ctypes.c_long

def ptrace(op, pid, addr=0, data=0):
    result = libc.ptrace(op, pid, addr, data)
    if result == -1:
        e = ctypes.get_errno()
        raise OSError(e, os.strerror(e))
    return result

def snapshot(pid):
    root = Path("/proc") / str(pid)
    status = {}
    for line in (root / "status").read_text().splitlines():
        key, _, val = line.partition(":")
        if key in {"Name", "VmSize", "VmPeak", "VmRSS", "VmHWM", "Threads"}:
            status[key] = val.strip()
    limits = (root / "limits").read_text()
    for line in limits.splitlines():
        if line.startswith(("Max address space", "Max cpu time", "Max file size")):
            status[line[:25].strip()] = line[25:].strip()
    if not all(k in status for k in ("VmSize", "VmPeak", "VmRSS")):
        raise RuntimeError("INCOMPLETE_STOPPED_PROC_SNAPSHOT")
    return status

def trace(path, cmd):
    if os.uname().machine != "x86_64":
        raise RuntimeError("UNSUPPORTED_ARCH")
    pid = os.fork()
    if pid == 0:
        try:
            ptrace(TRACEME, 0)
            os.kill(os.getpid(), signal.SIGSTOP)
            os.execvp(cmd[0], cmd)
        except BaseException:
            os._exit(126)
    events = 0
    total = 0
    entry = None
    rc = 125
    with open(path, "x", encoding="utf-8", buffering=1) as out:
        def emit(d):
            out.write(json.dumps(d, sort_keys=True) + "\n")
        emit({"type":"start", "tracee_pid":pid, "command":cmd})
        try:
            _, st = os.waitpid(pid, 0)
            if not os.WIFSTOPPED(st) or os.WSTOPSIG(st) != signal.SIGSTOP:
                raise RuntimeError("INITIAL_STOP_FAILED")
            ptrace(SETOPTIONS, pid, 0, OPTIONS)
            deliver = 0
            while True:
                ptrace(SYSCALL, pid, 0, deliver)
                _, st = os.waitpid(pid, 0)
                if os.WIFEXITED(st):
                    rc = os.WEXITSTATUS(st)
                    break
                if os.WIFSIGNALED(st):
                    rc = 128 + os.WTERMSIG(st)
                    break
                if not os.WIFSTOPPED(st):
                    raise RuntimeError("UNKNOWN_WAIT_STATUS")
                sig = os.WSTOPSIG(st)
                deliver = 0
                if sig == (signal.SIGTRAP | 0x80):
                    buf = ctypes.create_string_buffer(128)
                    n = ptrace(GETINFO, pid, len(buf), ctypes.addressof(buf))
                    op, arch = struct.unpack_from("=B3xI", buf)
                    if arch != ARCH:
                        raise RuntimeError("UNSUPPORTED_SYSCALL_ARCH")
                    if op == 1 and n >= 80:
                        nr, *args = struct.unpack_from("=7Q", buf, 24)
                        entry = (nr, args)
                    elif op == 2 and n >= 33:
                        ret, is_error = struct.unpack_from("=qB", buf, 24)
                        total += 1
                        if entry is not None:
                            nr, args = entry
                            # Linux brk returns the old break on rejection, not -ENOMEM.
                            failed = (nr in (9,25) and is_error and ret == -12)
                            rejected_brk = nr == 12 and args[0] != 0 and ret != args[0]
                            if failed or rejected_brk:
                                events += 1
                                if events > MAX_EVENTS:
                                    raise RuntimeError("FAILURE_EVENT_CAP_EXCEEDED")
                                emit({"type":"allocation_failure", "syscall":NAMES[nr],
                                      "args":args, "return":ret, "errno":12 if failed else None,
                                      "requested_bytes":args[1] if nr == 9 else args[2] if nr == 25 else None,
                                      "requested_break":args[0] if nr == 12 else None,
                                      "monotonic_ns":time.monotonic_ns(),
                                      "proc":snapshot(pid)})
                        entry = None
                    else:
                        raise RuntimeError("UNEXPECTED_SYSCALL_INFO")
                elif sig == signal.SIGTRAP and (st >> 16) == 4:
                    pass  # PTRACE_EVENT_EXEC
                else:
                    deliver = sig
            emit({"type":"end", "exit":rc, "syscall_exits":total, "events":events})
            return rc
        except BaseException as exc:
            emit({"type":"tracer_error", "message":repr(exc)})
            try:
                os.kill(pid, signal.SIGKILL)
                os.waitpid(pid, 0)
            except (ProcessLookupError, ChildProcessError):
                pass
            raise

def preflight():
    # Fresh, deliberately impossible mapping; no provider execution.
    code = ("import ctypes; c=ctypes.CDLL(None,use_errno=True);"
            "c.mmap.restype=ctypes.c_void_p;"
            "p=c.mmap(None,ctypes.c_size_t(268435456),3,34,-1,0);"
            "assert p==ctypes.c_void_p(-1).value and ctypes.get_errno()==12")
    with tempfile.TemporaryDirectory(prefix="pc-5001-tracer-preflight-") as tmp:
        path = Path(tmp)/"probe.jsonl"
        p = subprocess.run([sys.executable, __file__, "--trace", str(path), "--",
                            "prlimit", "--as=134217728", "--", sys.executable, "-c", code],
                           timeout=30, check=True)
        rows = [json.loads(l) for l in path.read_text().splitlines()]
        assert p.returncode == 0 and rows[-1]["type"] == "end"
        assert any(r.get("syscall") == "mmap" and r.get("errno") == 12
                   and r.get("requested_bytes") == 268435456
                   and "VmPeak" in r.get("proc", {}) for r in rows), rows
        return rows

def main():
    import hashlib
    base_path = Path(__file__).with_name("provider_5001_memory_diagnostic.py")
    data = base_path.read_bytes()
    blob = hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
    if blob != BASE_BLOB:
        raise RuntimeError("BASE_DIAGNOSTIC_BLOB_DRIFT")
    spec = importlib.util.spec_from_file_location("pinned_diagnostic", base_path)
    base = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    probe = preflight()
    if sys.argv[1:] == ["--preflight"]:
        print(json.dumps(probe, sort_keys=True))
        return 0
    real_run = subprocess.run
    interceptions = 0
    class Proxy:
        def __getattr__(self, key):
            return getattr(subprocess, key)
        def run(self, command, *args, **kwargs):
            nonlocal interceptions
            if isinstance(command, list) and command[:2] == ["/usr/bin/time","-v"]:
                interceptions += 1
                if interceptions != 1 or command[4:9] != ["timeout","-k","2s","900s","prlimit"]:
                    raise RuntimeError("COMMAND_ANCHOR_OR_COUNT")
                if command[9:13] != ["--as=536870912","--cpu=900","--fsize=2147483648","--"]:
                    raise RuntimeError("RESOURCE_LIMIT_DRIFT")
                out = Path(command[3]).parent
                (out/"syscall-preflight.json").write_text(json.dumps(probe, indent=2)+"\n")
                # /usr/bin/time and timeout retained; tracer is outside prlimit.
                traced = command[:8]+[sys.executable, str(Path(__file__).resolve()), "--trace",
                          str(out/"syscall-failures.jsonl"), "--"]+command[8:]
                (out/"traced-command.json").write_text(json.dumps(traced, indent=2)+"\n")
                return real_run(traced, *args, **kwargs)
            return real_run(command, *args, **kwargs)
    base.subprocess = Proxy()
    rc = base.main()
    if interceptions != 1:
        raise RuntimeError("NO_SINGLE_PROVIDER_INVOCATION")
    return rc

if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "--trace" and sys.argv[3] == "--":
        raise SystemExit(trace(sys.argv[2], sys.argv[4:]))
    raise SystemExit(main())
