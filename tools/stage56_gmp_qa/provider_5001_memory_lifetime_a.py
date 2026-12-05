#!/usr/bin/env python3
"""PC-BRANCH-PHP-MALAY: owner-approved memory-lifetime prototype A, NOT acceptance.

Runs year 5001 baseline provider once with the exact patched BigInt candidate
from the QA checkout, applied only to a disposable detached production worktree.
The original production BigInt and instrumented interleaving source are restored
before the base diagnostic's integrity checks. No production source edits.
Tracer runs OUTSIDE tracee limits; stop at syscall exit, read /proc while stopped.
Linux x86_64 only; bounded phase-only callback; no provider-pair rerun.
Stack words are candidates, not unwound frames; this cannot prove a repair.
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
BIGINT_PATH = "src/BigInt.php"
BASELINE_BIGINT_BLOB = "3ec9a816ed2c704998018abab36efa5a8e98d20c"
BASELINE_BIGINT_SHA256 = "85c94eda4bb3d046954ac7561a322da26191548d7deabb423b3b40e1e4c0cefe"
CANDIDATE_BIGINT_BLOB = "049bdf73242b24a51357da1ab832df6c92c69d83"
CANDIDATE_BIGINT_SHA256 = "db465b10a1c3e1177a049caed9532a7128f107a2c76bbd52c6be590b0fc883b0"
INTERLEAVING_PATH = "src/Patches/MonthWeavingInterleaving56.php"
INTERLEAVING_BLOB = "05a348188f1752c8f10699ea7b76ecd24ad44238"
REBUILD_SUFFIX_EVENT_CAP = 1024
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

def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def patch_rebuild_suffix_source(original: bytes) -> bytes:
    text = original.decode("utf-8")
    def exact(old: str, new: str, label: str) -> None:
        nonlocal text
        if text.count(old) != 1:
            raise RuntimeError("REBUILDSUFFIX_PATCH_ANCHOR:" + label)
        text = text.replace(old, new, 1)

    exact(
        """    private int $scratchLoads = 0;
""",
        """    private int $scratchLoads = 0;
    private const DP_PROFILE_EVENT_CAP = 1024;
    private static int $dpProfileEventCount = 0;
    private static bool $dpProfileCapped = false;
""",
        "bounded_event_cap_properties",
    )
    exact(
        """        for ($index = $stop; $index >= $start; --$index) {
            $qMax = $needed[$index];
            if ($index === $this->monthCount - 1) {
""",
        """        for ($index = $stop; $index >= $start; --$index) {
            $qMax = $needed[$index];
            if ($profileEnabled) self::writeDpProfile($profilePath, [
                'event'=>'row_start', 'id'=>$profileId, 'index'=>$index,
                'q_max'=>$qMax, 'cells'=>$index === $this->monthCount - 1 ? 0 : $qMax,
                'timestamp_ns'=>hrtime(true)]);
            if ($index === $this->monthCount - 1) {
""",
        "row_start_marker",
    )
    exact("'event'=>'row', 'id'=>$profileId,", "'event'=>'row_end', 'id'=>$profileId,", "row_end_marker")
    exact(
        """    private static function writeDpProfile(string $path, array $record): void
    {
        $record['allocated_bytes'] = memory_get_usage(true);
""",
        """    private static function writeDpProfile(string $path, array $record): void
    {
        if (self::$dpProfileCapped) return;
        if (self::$dpProfileEventCount >= self::DP_PROFILE_EVENT_CAP - 1) {
            $record = ['event'=>'cap', 'max_events'=>self::DP_PROFILE_EVENT_CAP,
                'timestamp_ns'=>hrtime(true)];
            self::$dpProfileCapped = true;
        }
        ++self::$dpProfileEventCount;
        $record['marker_seq'] = self::$dpProfileEventCount;
        $record['allocated_bytes'] = memory_get_usage(true);
""",
        "bounded_writeDpProfile",
    )
    exact("        $this->rebuildSuffix($lastSeen, $q);", "        // QA memory prototype: stale local row aliases must not outlive eviction.\n        unset($cached, $checkpoint);\n        $this->rebuildSuffix($lastSeen, $q);", "memory_lifetime_0")
    exact("        // A covering checkpoint is the exact same DP row, possibly with extra", "        // QA memory prototype: obsolete checkpoints cannot cover a forward suffix.\n        // On a later backward request, absent rows are recomputed by the original recurrence.\n        foreach (array_keys($this->suffixCheckpoints) as $oldIndex) {\n            if ($oldIndex < $start) unset($this->suffixCheckpoints[$oldIndex]);\n        }\n        // A covering checkpoint is the exact same DP row, possibly with extra", "memory_lifetime_1")
    exact("        // At most five absolute checkpoints (8,16,24,32,40); reserve", "        // Release the search alias; $following owns the selected row, if any.\n        unset($checkpoint);\n        // At most five absolute checkpoints (8,16,24,32,40); reserve", "memory_lifetime_2")
    patched = text.encode("utf-8")
    if patched == original:
        raise RuntimeError("REBUILDSUFFIX_PATCH_NO_CHANGE")
    return patched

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

def rebuild_suffix_analysis(out: Path, rows: list[dict], phases: list[dict],
                            fine: list[dict], patch_info: dict | None) -> None:
    if patch_info is None:
        raise RuntimeError("REBUILDSUFFIX_PATCH_PROVENANCE_MISSING")
    marker_path = out / "structure.json.rebuild-suffix.jsonl"
    if not marker_path.is_file():
        raise RuntimeError("REBUILDSUFFIX_MARKERS_MISSING")
    marker_lines = marker_path.read_text().splitlines()
    if not 0 < len(marker_lines) <= REBUILD_SUFFIX_EVENT_CAP:
        raise RuntimeError("REBUILDSUFFIX_MARKER_COUNT_CAP")
    markers = [json.loads(line) for line in marker_lines]
    if [m.get("marker_seq") for m in markers] != list(range(1, len(markers) + 1)):
        raise RuntimeError("REBUILDSUFFIX_MARKER_SEQUENCE")
    if any(a["timestamp_ns"] > b["timestamp_ns"] for a, b in zip(markers, markers[1:])):
        raise RuntimeError("REBUILDSUFFIX_MARKER_TIME_ORDER")
    if any(m.get("event") not in {"start", "row_start", "row_end", "end", "cap"} for m in markers):
        raise RuntimeError("REBUILDSUFFIX_MARKER_EVENT")
    cap_hit = any(m["event"] == "cap" for m in markers)
    if cap_hit and markers[-1]["event"] != "cap":
        raise RuntimeError("REBUILDSUFFIX_CAP_NOT_TERMINAL")

    rebuild_starts = {m["id"]: m for m in markers if m["event"] == "start"}
    rebuild_ends = {m["id"]: m for m in markers if m["event"] == "end"}
    row_starts = {(m["id"], m["index"]): m for m in markers if m["event"] == "row_start"}
    row_ends = {(m["id"], m["index"]): m for m in markers if m["event"] == "row_end"}
    if not set(rebuild_ends).issubset(rebuild_starts) or not set(row_ends).issubset(row_starts):
        raise RuntimeError("REBUILDSUFFIX_MARKER_ORPHAN_END")
    if not cap_hit and (set(rebuild_starts) != set(rebuild_ends) or set(row_starts) != set(row_ends)):
        raise RuntimeError("REBUILDSUFFIX_MARKER_PAIRING")
    for key, start_marker in row_starts.items():
        end_marker = row_ends.get(key)
        if end_marker is not None and start_marker["timestamp_ns"] >= end_marker["timestamp_ns"]:
            raise RuntimeError("REBUILDSUFFIX_ROW_TIME")

    attributions = []
    for failure in rows:
        if failure["type"] != "allocation_failure":
            continue
        stamp = failure["monotonic_ns"]
        phase_matches = [a["stage"] for a, b in zip(phases[::2], phases[1::2])
                         if a["monotonic_ns"] <= stamp <= b["monotonic_ns"]]
        sub_matches = [a["stage"] for a, b in zip(fine[::2], fine[1::2])
                       if a["monotonic_ns"] <= stamp <= b["monotonic_ns"]]
        call_matches = []
        for ident, start_marker in rebuild_starts.items():
            end_marker = rebuild_ends.get(ident)
            if end_marker is not None and start_marker["timestamp_ns"] <= stamp <= end_marker["timestamp_ns"]:
                call_matches.append((ident, start_marker, end_marker))
        row_matches = []
        for key, start_marker in row_starts.items():
            end_marker = row_ends.get(key)
            if end_marker is not None and start_marker["timestamp_ns"] <= stamp <= end_marker["timestamp_ns"]:
                row_matches.append((key, start_marker, end_marker))
        if len(phase_matches) > 1 or len(sub_matches) > 1 or len(call_matches) > 1 or len(row_matches) > 1:
            raise RuntimeError("REBUILDSUFFIX_AMBIGUOUS_TIME_ATTRIBUTION")
        if row_matches and (not call_matches or row_matches[0][0][0] != call_matches[0][0]):
            raise RuntimeError("REBUILDSUFFIX_ROW_CALL_MISMATCH")

        call_doc = None
        if call_matches:
            ident, start_marker, end_marker = call_matches[0]
            call_doc = {k: start_marker.get(k) for k in
                        ("id", "start", "stop", "q_start", "planned_cells", "checkpoint_reused", "month_count")}
            call_doc["end_timestamp_ns"] = end_marker["timestamp_ns"]
        row_doc = None
        if row_matches:
            (ident, index), start_marker, end_marker = row_matches[0]
            row_doc = {
                "rebuild_id": ident, "index": index, "q_max": start_marker.get("q_max"),
                "start_timestamp_ns": start_marker["timestamp_ns"],
                "end_timestamp_ns": end_marker["timestamp_ns"],
                "start_allocated_bytes": start_marker.get("allocated_bytes"),
                "end_allocated_bytes": end_marker.get("allocated_bytes"),
                "end_process_peak_bytes": end_marker.get("process_peak_bytes"),
            }
        location = ("inside_rebuildSuffix_row" if row_doc else
                    "inside_rebuildSuffix_nonrow" if call_doc else "outside_rebuildSuffix")
        item = {
            "exit_seq": failure["exit_seq"], "failure_kind": failure["failure_kind"],
            "errno": failure.get("errno"), "requested_bytes": failure.get("requested_bytes"),
            "phase": phase_matches or ["outside_marked_phases"], "provider_subphase": sub_matches,
            "rebuildSuffix_location": location, "rebuild_call": call_doc, "row": row_doc,
        }
        attributions.append(item)
        if failure["proc"]["Name"].startswith("php"):
            assert len(phase_matches) == 1
            assert len(sub_matches) == (1 if phase_matches == ["provider"] else 0)
            assert failure["caller"]["elf_evidence"]["offset_candidates"]
        print(json.dumps(item, sort_keys=True))

    attribution_doc = {
        "schema_version": 1, "event_cap": REBUILD_SUFFIX_EVENT_CAP,
        "marker_count": len(markers), "cap_hit": cap_hit, "attributions": attributions,
    }
    (out / "rebuild-suffix-attribution.json").write_text(
        json.dumps(attribution_doc, indent=2, sort_keys=True) + "\n"
    )
    instrumentation = {
        **patch_info, "event_cap": REBUILD_SUFFIX_EVENT_CAP,
        "marker_file": marker_path.name, "marker_count": len(markers),
        "marker_cap_hit": cap_hit, "row_events": ["row_start", "row_end"],
        "unrank_bucket_profiling_enabled": False, "dp_rebuild_profiling_enabled": True,
    }
    (out / "rebuild-suffix-instrumentation.json").write_text(
        json.dumps(instrumentation, indent=2, sort_keys=True) + "\n"
    )

    provenance_path = out / "provenance.json"
    provenance = json.loads(provenance_path.read_text())
    provenance.pop("provider_and_algorithm_sources_unchanged", None)
    provenance.pop("profile_files_created", None)
    provenance["production_provider_and_algorithm_sources_unchanged"] = True
    provenance["temporary_qa_copy_source_instrumented"] = True
    provenance["temporary_qa_patch_scope"] = patch_info["patch_scope"]
    provenance["temporary_qa_interleaving_source"] = patch_info["interleaving_source"]
    provenance["temporary_qa_bigint_candidate"] = patch_info["bigint_candidate"]
    provenance["candidate_bigint_applied_to_baseline"] = True
    provenance["allocation_failure_events"] = len(attributions)
    provenance["mmap_enomem_events"] = sum(
        1 for item in attributions if item["failure_kind"] == "enomem"
    )
    provenance["qa_profiling_disabled"] = False
    provenance["dp_rebuild_profiling_enabled"] = True
    provenance["unrank_bucket_profiling_enabled"] = False
    provenance["rebuild_suffix_marker_file"] = marker_path.name
    provenance["rebuild_suffix_marker_count"] = len(markers)
    provenance["rebuild_suffix_marker_cap"] = REBUILD_SUFFIX_EVENT_CAP
    provenance["rebuild_suffix_marker_cap_hit"] = cap_hit
    provenance["rebuild_suffix_markers_created"] = True
    provenance["rebuild_suffix_attributions"] = attributions
    provenance_path.write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n")

    diagnostic_result = (
        "MMAP_ENOMEM_PERSISTS_WITH_BOUNDED_REBUILDSUFFIX_MARKERS"
        if provenance.get("mmap_enomem_warning")
        else "NO_MMAP_ENOMEM_RECORDED_WITH_BOUNDED_REBUILDSUFFIX_MARKERS"
    )
    (out / "diagnostic-result.txt").write_text(diagnostic_result + "\n")
    manifest = []
    for path in sorted(out.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS":
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            manifest.append(f"{digest}  {path.relative_to(out).as_posix()}")
    (out / "SHA256SUMS").write_text("\n".join(manifest) + "\n")
    print("REBUILD_SUFFIX_MARKERS", len(markers), "CAP_HIT", cap_hit)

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
    qa_bigint_path = Path(__file__).resolve().parents[2] / BIGINT_PATH
    candidate_bigint_bytes = qa_bigint_path.read_bytes()
    if (base.SOURCE_BLOBS.get(BIGINT_PATH) != BASELINE_BIGINT_BLOB or
            git_blob_sha(candidate_bigint_bytes) != CANDIDATE_BIGINT_BLOB or
            hashlib.sha256(candidate_bigint_bytes).hexdigest() != CANDIDATE_BIGINT_SHA256):
        raise RuntimeError("QA_BIGINT_CANDIDATE_LOCK")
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
        if ($edge === 'end' && str_ends_with($stage, '_choice')) {
            if (($metadata['status'] ?? null) !== 'ok') throw new RuntimeException('CHOICE_STATUS');
            $keys = array_flip(['bowl','seal','count','stream_first','stream_step','rank']);
            $choice = array_intersect_key($metadata, $keys);
            if (count($choice) !== 6) throw new RuntimeException('CHOICE_FIELDS');
            $choiceLine = json_encode(['stage'=>$stage,'choice'=>$choice],JSON_THROW_ON_ERROR) . "\\n";
            if (strlen($choiceLine)>65536 || file_put_contents($finePath.'.choices.jsonl',$choiceLine,FILE_APPEND)!==strlen($choiceLine)) throw new RuntimeException('CHOICE_WRITE');
        }
    };
    // QA-only bounded rebuildSuffix markers; no per-cell or unrank-bucket profiling.
    $rebuildSuffixPath = $args[6] . '.rebuild-suffix.jsonl';
    if (file_exists($rebuildSuffixPath) && !unlink($rebuildSuffixPath)) throw new RuntimeException('REBUILD_SUFFIX_TRACE_RESET');
    if (!putenv('STAGE56_DP_PROFILE_PATH=' . $rebuildSuffixPath)) throw new RuntimeException('REBUILD_SUFFIX_TRACE_ENV');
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
    patch_info = None
    class Proxy:
        def __getattr__(self, key):
            return getattr(subprocess, key)
        def run(self, command, *args, **kwargs):
            nonlocal interceptions, patch_info
            if isinstance(command, list) and command[:2] == ["/usr/bin/time","-v"]:
                interceptions += 1
                if interceptions != 1 or command[4:9] != ["timeout","-k","2s","900s","prlimit"]:
                    raise RuntimeError("COMMAND_ANCHOR_OR_COUNT")
                if command[9:13] != ["--as=536870912","--cpu=900","--fsize=2147483648","--"]:
                    raise RuntimeError("RESOURCE_LIMIT_DRIFT")
                out = Path(command[3]).parent
                (out/"syscall-preflight.json").write_text(json.dumps(probe, indent=2)+"\n")
                script_candidates = [Path(x) for x in command if isinstance(x,str) and x.endswith("/tests/stage56_source_bound_php_year.php")]
                if len(script_candidates) != 1:
                    raise RuntimeError("TEMPORARY_WORKTREE_SCRIPT_ANCHOR")
                script_path = script_candidates[0].resolve(strict=True)
                worktree = script_path.parent.parent
                if worktree.name != "prod-no-profile":
                    raise RuntimeError("TEMPORARY_WORKTREE_NAME")
                if base.git(worktree,"rev-parse","HEAD").decode().strip() != base.PROD:
                    raise RuntimeError("TEMPORARY_WORKTREE_HEAD")
                before = base.git(worktree,"diff","--name-only").decode().splitlines()
                if before != [base.HARNESS]:
                    raise RuntimeError("TEMPORARY_WORKTREE_PREPATCH_SCOPE:"+repr(before))
                source_path = worktree / INTERLEAVING_PATH
                bigint_path = worktree / BIGINT_PATH
                original_source = source_path.read_bytes()
                original_blob = git_blob_sha(original_source)
                if original_blob != INTERLEAVING_BLOB:
                    raise RuntimeError("INTERLEAVING_SOURCE_BLOB_DRIFT:"+original_blob)
                original_bigint = bigint_path.read_bytes()
                original_bigint_blob = git_blob_sha(original_bigint)
                original_bigint_sha256 = hashlib.sha256(original_bigint).hexdigest()
                if (original_bigint_blob != BASELINE_BIGINT_BLOB or
                        original_bigint_sha256 != BASELINE_BIGINT_SHA256):
                    raise RuntimeError("BASELINE_BIGINT_BLOB_DRIFT")
                if (git_blob_sha(candidate_bigint_bytes) != CANDIDATE_BIGINT_BLOB or
                        hashlib.sha256(candidate_bigint_bytes).hexdigest() != CANDIDATE_BIGINT_SHA256):
                    raise RuntimeError("CANDIDATE_BIGINT_BYTES_DRIFT")

                patched_source = patch_rebuild_suffix_source(original_source)
                patched_blob = git_blob_sha(patched_source)
                source_path.write_bytes(patched_source)
                bigint_path.write_bytes(candidate_bigint_bytes)
                lint = real_run([command[13],"-l",str(source_path)],capture_output=True,text=True,timeout=30)
                if lint.returncode != 0:
                    raise RuntimeError("TEMPORARY_REBUILDSUFFIX_PHP_LINT:"+lint.stdout+lint.stderr)
                bigint_lint = real_run([command[13],"-l",str(bigint_path)],capture_output=True,text=True,timeout=30)
                if bigint_lint.returncode != 0:
                    raise RuntimeError("TEMPORARY_CANDIDATE_BIGINT_PHP_LINT:"+bigint_lint.stdout+bigint_lint.stderr)
                (out/"rebuild-suffix-source-lint.txt").write_text(lint.stdout.strip()+"\n")
                (out/"candidate-bigint-lint.txt").write_text(bigint_lint.stdout.strip()+"\n")
                expected_scope = sorted([base.HARNESS,INTERLEAVING_PATH,BIGINT_PATH])
                changed = base.git(worktree,"diff","--name-only").decode().splitlines()
                if sorted(changed) != expected_scope:
                    raise RuntimeError("TEMPORARY_WORKTREE_PATCH_SCOPE:"+repr(changed))
                diff = base.git(worktree,"diff","--binary","--",INTERLEAVING_PATH)
                (out/"rebuild-suffix-source.diff").write_bytes(diff)
                bigint_diff = base.git(worktree,"diff","--binary","--",BIGINT_PATH)
                (out/"bigint-candidate.diff").write_bytes(bigint_diff)
                patch_info = {
                    "production_head":base.PROD,
                    "patch_scope":expected_scope,
                    "interleaving_source":{
                        "path":INTERLEAVING_PATH,
                        "original_blob":original_blob,
                        "patched_blob":patched_blob,
                        "original_sha256":hashlib.sha256(original_source).hexdigest(),
                        "patched_sha256":hashlib.sha256(patched_source).hexdigest(),
                        "temporary_worktree_only":True,
                    },
                    "bigint_candidate":{
                        "path":BIGINT_PATH,
                        "baseline_blob":original_bigint_blob,
                        "baseline_sha256":original_bigint_sha256,
                        "candidate_blob":CANDIDATE_BIGINT_BLOB,
                        "candidate_sha256":CANDIDATE_BIGINT_SHA256,
                        "candidate_from_qa_checkout":True,
                        "temporary_worktree_only":True,
                    },
                }
                # /usr/bin/time and timeout retained; tracer is outside prlimit.
                traced = command[:8]+[sys.executable, str(Path(__file__).resolve()), "--trace",
                          str(out/"syscall-failures.jsonl"), "--"]+command[8:]
                (out/"traced-command.json").write_text(json.dumps(traced, indent=2)+"\n")
                result = real_run(traced, *args, **kwargs)
                # Both QA-only source overlays are checked byte-for-byte, then
                # restored before the pinned base diagnostic checks worktree scope.
                after = base.git(worktree,"diff","HEAD","--name-only").decode().splitlines()
                staged = base.git(worktree,"diff","--cached","--name-only")
                untracked = base.git(worktree,"ls-files","--others","--exclude-standard")
                if sorted(after) != expected_scope or staged or untracked:
                    raise RuntimeError("TEMPORARY_WORKTREE_POSTRUN_SCOPE:"+repr((after,staged,untracked)))
                if git_blob_sha(source_path.read_bytes()) != patched_blob:
                    raise RuntimeError("TEMPORARY_INTERLEAVING_SOURCE_DRIFT")
                if git_blob_sha(bigint_path.read_bytes()) != CANDIDATE_BIGINT_BLOB:
                    raise RuntimeError("TEMPORARY_CANDIDATE_BIGINT_DRIFT")
                source_path.write_bytes(original_source)
                bigint_path.write_bytes(original_bigint)
                restored = base.git(worktree,"diff","HEAD","--name-only").decode().splitlines()
                if (restored != [base.HARNESS] or source_path.read_bytes() != original_source or
                        bigint_path.read_bytes() != original_bigint):
                    raise RuntimeError("TEMPORARY_WORKTREE_RESTORE_SCOPE:"+repr(restored))
                if git_blob_sha(source_path.read_bytes()) != INTERLEAVING_BLOB:
                    raise RuntimeError("TEMPORARY_INTERLEAVING_RESTORE_BLOB")
                if git_blob_sha(bigint_path.read_bytes()) != BASELINE_BIGINT_BLOB:
                    raise RuntimeError("TEMPORARY_BIGINT_RESTORE_BLOB")
                (out/"worktree-scope-receipt.json").write_text(json.dumps({
                    "before_restore": sorted(after),
                    "after_restore": restored,
                    "staged_empty": not staged,
                    "untracked_empty": not untracked,
                    "instrumented_blob": patched_blob,
                    "restored_blob": original_blob,
                    "bigint_baseline_blob": original_bigint_blob,
                    "bigint_baseline_sha256": original_bigint_sha256,
                    "bigint_candidate_blob": CANDIDATE_BIGINT_BLOB,
                    "bigint_candidate_sha256": CANDIDATE_BIGINT_SHA256,
                    "bigint_restored_blob": git_blob_sha(bigint_path.read_bytes()),
                    "bigint_candidate_applied_to_baseline": True,
                    "temporary_worktree_only": True,
                },indent=2,sort_keys=True)+"\n")
                return result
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
        rebuild_suffix_analysis(out, rows, phases, fine, patch_info)
    return rc

if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "--trace" and sys.argv[3] == "--":
        raise SystemExit(trace(sys.argv[2], sys.argv[4:]))
    raise SystemExit(main())
