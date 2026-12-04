#!/usr/bin/env python3
"""PC-BRANCH-PHP-MALAY: single-year QA-only syscall witness, NOT acceptance.

Use existing pinned no-profile harness and unchanged prlimit/time command.
Tracer runs OUTSIDE tracee limits; stop at syscall exit, read /proc while stopped.
Linux x86_64 only; bounded phase-only callback; no production source edits.
The provider callback also selects the existing traced choice path; this is not a baseline equivalence proof.
A syscall witness cannot by itself identify the PHP caller or prove a repair.
"""
import ctypes
import hashlib
import re
import shutil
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
MAX_STOPS = 250000
MAX_TRACE_BYTES = 128 * 1024 * 1024
STACK_WORDS = 32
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

def caller_snapshot(pid, ip, sp):
    maps = (Path("/proc") / str(pid) / "maps").read_text().splitlines()
    executable = []
    for line in maps:
        fields = line.split(None, 5)
        lo, hi = (int(x, 16) for x in fields[0].split("-"))
        if "x" in fields[1]:
            executable.append({"lo":lo, "hi":hi, "offset":int(fields[2],16),
                               "module":fields[5] if len(fields)>5 else "",
                               "device":fields[3], "inode":int(fields[4])})
    def locate(addr):
        for m in executable:
            if m["lo"] <= addr < m["hi"]:
                return {"module":m["module"], "file_offset":addr-m["lo"]+m["offset"]}
        return None
    words = []
    stack_error = None
    try:
        with open(f"/proc/{pid}/mem","rb",buffering=0) as mem:
            mem.seek(sp)
            raw = mem.read(STACK_WORDS * 8)
        for offset in range(0, len(raw)-7, 8):
            value = struct.unpack_from("=Q",raw,offset)[0]
            words.append({"offset":offset, "value":value, "executable":locate(value)})
    except OSError as exc:
        stack_error = repr(exc)
    return {"ip":ip,"sp":sp,"ip_module":locate(ip),"stack_words":words,
            "stack_error":stack_error,"executable_maps":executable}

def capture_elf(directory, pid, caller):
    """Capture mapped files; stack words are NOT unwound frames."""
    root = directory / "elf"
    root.mkdir(exist_ok=True)
    modules = {}
    exe = os.stat(f"/proc/{pid}/exe")
    for m in caller["executable_maps"]:
        module = m["module"]
        if not module.startswith("/") or module.endswith(" (deleted)"):
            continue
        source = Path(f"/proc/{pid}/root") / module.lstrip("/")
        st = source.stat()
        role = ("php" if (st.st_dev,st.st_ino)==(exe.st_dev,exe.st_ino)
                else "libc" if source.name in ("libc.so.6","libc.so") else None)
        if role is None:
            continue
        dev = tuple(int(x, 16) for x in m["device"].split(":"))
        if (os.major(st.st_dev),os.minor(st.st_dev),st.st_ino) != (*dev,m["inode"]):
            raise RuntimeError("ELF_MAPPING_IDENTITY_DRIFT:"+module)
        if not 0<st.st_size<=32*1024*1024 or any(v["role"]==role for v in modules.values()):
            raise RuntimeError("ELF_SIZE_OR_ROLE:"+role)
        target = root/(role+".elf")
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        if not target.exists():
            shutil.copyfile(source,target)
        raw=target.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=digest or raw[:6]!=b"\x7fELF\x02\x01":
            raise RuntimeError("ELF_COPY_DRIFT:"+role)
        report=subprocess.run(["readelf","-W","-n","-l","-s",str(target)],
                              capture_output=True,check=True,timeout=20).stdout
        if len(report)>16*1024*1024:
            raise RuntimeError("ELF_REPORT_CAP")
        (root/(role+".readelf.txt")).write_bytes(report)
        ids=set(re.findall(rb"Build ID: ([0-9a-f]+)",report))
        if len(ids)!=1:
            raise RuntimeError("ELF_BUILD_ID_MISSING_OR_AMBIGUOUS:"+role)
        modules[module]={"role":role,"sha256":digest,"build_id":next(iter(ids)).decode(),
                         "size":len(raw),"device":m["device"],"inode":m["inode"]}
    if {v["role"] for v in modules.values()}!={"php","libc"}:
        raise RuntimeError("PHP_LIBC_ELF_NOT_BOTH_CAPTURED")
    candidates=[]
    for kind,loc in [("stopped_ip",caller["ip_module"])]+[
            ("stack_word_candidate",word["executable"]) for word in caller["stack_words"]]:
        if not loc or loc["module"] not in modules:
            continue
        info=modules[loc["module"]]
        target=root/(info["role"]+".elf")
        with target.open("rb") as f:
            hdr=f.read(64)
            phoff=struct.unpack_from("<Q",hdr,32)[0]
            entsize,n=struct.unpack_from("<HH",hdr,54)
            if entsize!=56 or not 0<n<=128:
                raise RuntimeError("ELF_PROGRAM_HEADER")
            f.seek(phoff)
            ph=f.read(entsize*n)
        offset=loc["file_offset"]
        addresses=[]
        for i in range(n):
            typ,flags,off,va,pa,filesz,memsz,align=struct.unpack_from("<IIQQQQQQ",ph,i*entsize)
            if typ==1 and flags&1 and off<=offset<off+filesz:
                addresses.append(va+offset-off)
        if len(addresses)!=1:
            raise RuntimeError("ELF_OFFSET_NOT_UNIQUE")
        address=addresses[0]
        symbol=subprocess.run(["addr2line","-f","-C","-e",str(target),hex(address)],
                              capture_output=True,text=True,check=True,timeout=10).stdout.strip()
        candidates.append({"kind":kind,**loc,"elf_virtual_address":address,
                           "symbol_candidate":symbol,"build_id":info["build_id"]})
    return {"modules":modules,"offset_candidates":candidates,"stack_unwinding_performed":False}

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
    stops = 0
    entries = 0
    trace_bytes = 0
    entry = None
    rc = 125
    with open(path, "x", encoding="utf-8", buffering=1) as out:
        def emit(d):
            nonlocal trace_bytes
            line = json.dumps(d, sort_keys=True, separators=(",",":")) + "\n"
            trace_bytes += len(line.encode("utf-8"))
            if trace_bytes > MAX_TRACE_BYTES:
                raise RuntimeError("TRACE_BYTE_CAP_EXCEEDED")
            out.write(line)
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
                    stops += 1
                    if stops > MAX_STOPS:
                        raise RuntimeError("SYSCALL_STOP_CAP_EXCEEDED")
                    ip, sp = struct.unpack_from("=QQ",buf,8)
                    stamp = time.monotonic_ns()
                    if op == 1 and n >= 80:
                        nr, *args = struct.unpack_from("=7Q", buf, 24)
                        if entry is not None:
                            raise RuntimeError("UNPAIRED_ENTRY")
                        entries += 1
                        entry = (nr, args, stops)
                        emit({"type":"syscall_entry","seq":stops,"monotonic_ns":stamp,
                              "nr":nr,"args":args,"ip":ip,"sp":sp,
                              "requested_bytes":args[1] if nr==9 else args[2] if nr==25 else None,
                              "requested_break":args[0] if nr==12 else None})
                    elif op == 2 and n >= 33:
                        ret, is_error = struct.unpack_from("=qB", buf, 24)
                        total += 1
                        emit({"type":"syscall_exit","seq":stops,"monotonic_ns":stamp,
                              "entry_seq":entry[2] if entry else None,
                              "nr":entry[0] if entry else None,"return":ret,
                              "is_error":bool(is_error),"ip":ip,"sp":sp})
                        if entry is not None:
                            nr, args, entry_seq = entry
                            # Linux brk returns the old break on rejection, not -ENOMEM.
                            failed = (nr in (9,25) and is_error and ret == -12)
                            rejected_brk = nr == 12 and args[0] != 0 and ret != args[0]
                            if failed or rejected_brk:
                                events += 1
                                if events > MAX_EVENTS:
                                    raise RuntimeError("FAILURE_EVENT_CAP_EXCEEDED")
                                caller = caller_snapshot(pid,ip,sp)
                                proc = snapshot(pid)
                                if proc["Name"].startswith("php"):
                                    caller["elf_evidence"] = capture_elf(Path(path).parent,pid,caller)
                                emit({"type":"allocation_failure", "syscall":NAMES[nr],
                                      "args":args, "return":ret, "errno":12 if failed else None,
                                      "requested_bytes":args[1] if nr == 9 else args[2] if nr == 25 else None,
                                      "requested_break":args[0] if nr == 12 else None,
                                      "monotonic_ns":stamp, "entry_seq":entry_seq, "exit_seq":stops,
                                      "failure_kind":"enomem" if failed else "brk_rejected",
                                      "caller":caller, "proc":proc})
                        entry = None
                    else:
                        raise RuntimeError("UNEXPECTED_SYSCALL_INFO")
                elif sig == signal.SIGTRAP and (st >> 16) == 4:
                    pass  # PTRACE_EVENT_EXEC
                else:
                    deliver = sig
            emit({"type":"end", "exit":rc, "syscall_exits":total, "syscall_entries":entries,
                  "syscall_stops":stops,"events":events,"pending_entry_seq":entry[2] if entry else None})
            return rc
        except BaseException as exc:
            try:
                os.kill(pid, signal.SIGKILL)
                os.waitpid(pid, 0)
            except (ProcessLookupError, ChildProcessError):
                pass
            # A cap or I/O failure must not prevent tracee cleanup.
            try:
                emit({"type":"tracer_error", "message":repr(exc)})
            except (OSError, RuntimeError):
                pass
            raise

def validate_trace(rows):
    assert rows[0]["type"] == "start" and rows[-1]["type"] == "end"
    assert not any(r["type"]=="tracer_error" for r in rows)
    stops = [r for r in rows if r["type"] in ("syscall_entry","syscall_exit")]
    end = rows[-1]
    assert len(stops)==end["syscall_stops"]
    assert [r["seq"] for r in stops]==list(range(1,len(stops)+1))
    entries = {r["seq"]:r for r in stops if r["type"]=="syscall_entry"}
    exits = [r for r in stops if r["type"]=="syscall_exit"]
    assert len(entries)==end["syscall_entries"] and len(exits)==end["syscall_exits"]
    paired = [r["entry_seq"] for r in exits if r["entry_seq"] is not None]
    assert len(paired)==len(set(paired))
    assert set(entries)-set(paired)==({end["pending_entry_seq"]} if end["pending_entry_seq"] else set())
    for r in exits:
        if r["entry_seq"] is not None:
            assert entries[r["entry_seq"]]["nr"]==r["nr"]
    for r in rows:
        if r["type"]=="allocation_failure":
            assert r["entry_seq"] in entries and r["exit_seq"] in {x["seq"] for x in exits}
            assert r["caller"]["ip_module"] is not None
            assert r["caller"]["stack_words"] and r["caller"]["stack_error"] is None
    return end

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
        validate_trace(rows)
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
    old_patch = base.no_profile_harness
    def phase_harness(original):
        patched = old_patch(original).decode("utf-8")
        def exact(old,new):
            nonlocal patched
            if patched.count(old)!=1:
                raise RuntimeError("PHASE_ANCHOR:"+old)
            patched=patched.replace(old,new,1)
        exact("    $structure = $provider->buildVerified",
              """    $phasePath = $args[6] . '.phases.jsonl';
    $phaseMark = static function(string $stage,string $edge) use ($phasePath):void {
        $line = json_encode(['stage'=>$stage,'edge'=>$edge,'monotonic_ns'=>hrtime(true)],JSON_THROW_ON_ERROR) . "\\n";
        if (file_put_contents($phasePath,$line,FILE_APPEND)!==strlen($line)) throw new RuntimeException('PHASE_WRITE');
    };
    $phaseMark('provider','start');
    $structure = $provider->buildVerified""")
        exact("    unset($provider);","    $phaseMark('provider','end');\n    unset($provider);")
        exact("    $measureRoundtrip=static function(string $stage,callable $operation):mixed {\n        return $operation();",
              """    $measureRoundtrip=static function(string $stage,callable $operation) use ($phaseMark):mixed {
        $phaseMark($stage,'start');
        try { return $operation(); } finally { $phaseMark($stage,'end'); }""")
        exact("    $phaseMark('provider','start');",
              """    $finePath = $args[6] . '.provider-phases.jsonl';
    $fineCount = 0;
    $fineMark = static function(string $edge,string $stage,array $metadata) use ($finePath,&$fineCount):void {
        if (++$fineCount > 64) throw new RuntimeException('FINE_PHASE_CAP');
        $line = json_encode(['stage'=>$stage,'edge'=>$edge,'monotonic_ns'=>hrtime(true)],JSON_THROW_ON_ERROR) . "\\n";
        if (strlen($line)>256 || file_put_contents($finePath,$line,FILE_APPEND)!==strlen($line)) throw new RuntimeException('FINE_PHASE_WRITE');
    };
    $phaseMark('provider','start');""")
        exact("$trustedAnchor, $years[$idx], $trustedYear, $gateDay, null);",
              "$trustedAnchor, $years[$idx], $trustedYear, $gateDay, $fineMark);")
        return patched.encode("utf-8")
    base.no_profile_harness = phase_harness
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
    if rc == 0:
        out = Path(sys.argv[sys.argv.index("--output")+1])
        rows = [json.loads(l) for l in (out/"syscall-failures.jsonl").read_text().splitlines()]
        validate_trace(rows)
        phases = [json.loads(l) for l in (out/"structure.json.phases.jsonl").read_text().splitlines()]
        expected = ["provider","roundtrip_count","roundtrip_rank","roundtrip_unrank"]
        assert [(p["stage"],p["edge"]) for p in phases]==[(p,e) for p in expected for e in ("start","end")]
        assert all(a["monotonic_ns"]<=b["monotonic_ns"] for a,b in zip(phases,phases[1:]))
        fine = [json.loads(l) for l in (out/"structure.json.provider-phases.jsonl").read_text().splitlines()]
        expected_fine = ("read_gates","forced_cut_detection","cutlet_count_choice",
            "cutlet_partition_count","cutlet_partition_choice","cutlet_partition_unrank",
            "cutlet_name_count","cutlet_names_choice","cutlet_names_unrank","month_count_choice",
            "month_length_count","month_lengths_choice","month_length_unrank","month_weaving_count",
            "month_weaving_choice","month_weaving_unrank","month_name_count","month_names_choice",
            "month_names_unrank")
        assert [(p["stage"],p["edge"]) for p in fine]==[(p,e) for p in expected_fine for e in ("start","end")]
        assert all(a["monotonic_ns"]<=b["monotonic_ns"] for a,b in zip(fine,fine[1:]))
        assert phases[0]["monotonic_ns"]<=fine[0]["monotonic_ns"]<=fine[-1]["monotonic_ns"]<=phases[1]["monotonic_ns"]
        for r in rows:
            if r["type"]=="allocation_failure":
                matches = [a["stage"] for a,b in zip(phases[::2],phases[1::2])
                           if a["monotonic_ns"]<=r["monotonic_ns"]<=b["monotonic_ns"]]
                sub = [a["stage"] for a,b in zip(fine[::2],fine[1::2])
                       if a["monotonic_ns"]<=r["monotonic_ns"]<=b["monotonic_ns"]]
                if r["proc"]["Name"].startswith("php"):
                    assert len(matches)==1
                    assert len(sub)==(1 if matches==["provider"] else 0)
                    assert r["caller"]["elf_evidence"]["offset_candidates"]
                print(json.dumps({"provider_subphase":sub,"phase_attribution":matches or ["outside_marked_phases"],
                                  "exit_seq":r["exit_seq"],"failure_kind":r["failure_kind"]},sort_keys=True))
    return rc

if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "--trace" and sys.argv[3] == "--":
        raise SystemExit(trace(sys.argv[2], sys.argv[4:]))
    raise SystemExit(main())
