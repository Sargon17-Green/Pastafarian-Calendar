"""Read-only PE control-flow evidence. Candidate references are not proof of behavior."""
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import time

ROOT = Path(r"C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64")
OBJDUMP = Path(r"C:\Program Files\LLVM\bin\llvm-objdump.exe")
PINS = {
    "cl.exe": (677736, "e87e78b3ef6580b75aebda843f8a22e874612d9f766344046551399f898eb226"),
    "c1.dll": (3429728, "3b82d58d21354fdb611efdd5ab82ec0484acfa5f3de37ca6bea42c630ff2c24a"),
    "c2.dll": (10456376, "e2fdfd6505cd6e9b670922733a914fbf22cae5d226943290548f24eaf699267a"),
}
TARGETS = (
    "Not launching VCTIP: CLR not present",
    "Not launching VCTIP: VCTIP is already running",
    "Not launching VCTIP: Binary not found",
    "Not launching VCTIP: it is flagged as unstable",
    "vctip.exe",
)
START = time.monotonic()

def need(ok, message):
    if not ok:
        raise ValueError(message)

def deadline():
    need(time.monotonic() - START < 100, "static inspection deadline")

def sha(data):
    return hashlib.sha256(data).hexdigest()

def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")

class PE:
    def __init__(self, data):
        self.data = data
        self.sections = []
        need(data[:2] == b"MZ", "DOS signature")
        p = struct.unpack_from("<I", data, 0x3c)[0]
        need(data[p:p+4] == b"PE\0\0", "PE signature")
        machine, n, _, _, _, opt_size, _ = struct.unpack_from("<HHIIIHH", data, p+4)
        need(machine == 0x8664 and 0 < n <= 32, "machine/section count")
        o = p + 24
        need(struct.unpack_from("<H", data, o)[0] == 0x20b, "PE32+")
        self.base = struct.unpack_from("<Q", data, o+24)[0]
        for i in range(n):
            a = o + opt_size + i*40
            name, vs, va, rs, ro, _, _, _, _, flags = struct.unpack_from("<8sIIIIIIHHI", data, a)
            need(ro + rs <= len(data), "section bounds")
            self.sections.append(dict(name=name.rstrip(b"\0").decode("ascii", "replace"), rva=va, virtual_size=vs, raw=ro, size=rs, flags=flags))
        self.functions = []
        count = struct.unpack_from("<I", data, o+108)[0]
        if count >= 4 and opt_size >= 112+4*8:
            rva, size = struct.unpack_from("<II", data, o+112+3*8)
            raw = self.to_raw(rva)
            if raw is not None and size <= 4_000_000 and raw+size <= len(data):
                self.functions = [(s,e) for s,e,_ in struct.iter_unpack("<III", data[raw:raw+size-size%12]) if s < e]
        self.functions.sort()

    def to_rva(self, raw):
        for s in self.sections:
            if s["raw"] <= raw < s["raw"]+s["size"]:
                return s["rva"]+raw-s["raw"]
        return None

    def to_raw(self, rva):
        for s in self.sections:
            if s["rva"] <= rva < s["rva"]+s["size"]:
                return s["raw"]+rva-s["rva"]
        return None

    def containing(self, rva):
        import bisect
        i = bisect.bisect_right(self.functions, (rva, 0xffffffff))-1
        if i >= 0:
            s,e = self.functions[i]
            if s <= rva < e:
                return [s,e]
        return None

def inspect(name, pin, out, have_objdump):
    p = ROOT / name
    need(p.is_file() and not (p.stat().st_file_attributes & 0x400), "missing or reparse file")
    data = p.read_bytes()
    need((len(data), sha(data)) == pin, "historical file pin mismatch: "+name)
    pe = PE(data)
    targets = {}
    for text in TARGETS:
        for encoding in ("ascii", "utf-16le"):
            token = text.encode(encoding)
            start = 0
            while True:
                i = data.find(token, start)
                if i < 0:
                    break
                rva = pe.to_rva(i)
                if rva is not None:
                    targets.setdefault(rva, []).append({"text":text, "encoding":encoding, "file_offset":i})
                start = i+1
                need(len(targets) <= 128, "target count")
    refs = []
    # Candidate RIP-relative LEA/MOV references, confirmed only by disassembly.
    pattern = re.compile(rb"[\x40-\x4f][\x8d\x8b\x89][\x05\x0d\x15\x1d\x25\x2d\x35\x3d]")
    for s in pe.sections:
        if not s["flags"] & 0x20000000:
            continue
        end = s["raw"] + s["size"]
        for m in pattern.finditer(data, s["raw"], end):
            i = m.start()
            if i+7 > end:
                continue
            rva = pe.to_rva(i)
            dest = (rva+7+struct.unpack_from("<i", data, i+3)[0]) & 0xffffffff
            if dest in targets:
                refs.append({"instruction_rva":rva, "target_rva":dest, "target":targets[dest], "bytes":data[i:i+7].hex(), "function_range":pe.containing(rva)})
                need(len(refs) <= 128, "reference budget")
        deadline()
    result = {"name":name, "bytes":len(data), "sha256":sha(data), "image_base":pe.base, "targets":targets, "candidate_xrefs":refs, "disassembly":[], "limitations":["Candidate RIP-relative LEA/MOV references only; not exhaustive", "Unwind bounds may omit leaf functions", "Static output does not establish runtime reachability or supported switches."]}
    if have_objdump:
        # Bound both each function and total output. Start at unwind function boundary.
        ranges = set()
        for ref in refs:
            fn = ref["function_range"]
            if fn is None:
                continue
            start,end = fn
            if end-start <= 8192:
                ranges.add((start,end))
            else:
                result["limitations"].append("Function exceeds 8192-byte disassembly limit: "+hex(start))
        for start,end in sorted(ranges)[:10]:
            deadline()
            cmd = [str(OBJDUMP), "--disassemble", "--x86-asm-syntax=intel", "--start-address="+hex(pe.base+start), "--stop-address="+hex(pe.base+end), str(p)]
            completed = subprocess.run(cmd, capture_output=True, timeout=8, check=False)
            text = completed.stdout.decode("utf-8", "replace")
            err = completed.stderr.decode("utf-8", "replace")
            result["disassembly"].append({"start_rva":start, "end_rva":end, "exit":completed.returncode, "stdout_truncated":len(text)>48000, "stdout":text[:48000], "stderr":err[:2000]})
    else:
        result["limitations"].append("LLVM objdump unavailable; disassembly NOT_RUN")
    save(out/(name+".json"), result)
    return {"name":name,"targets":len(targets),"candidate_xrefs":len(refs),"disassembly_ranges":len(result["disassembly"]),"disassembly_success":sum(x["exit"]==0 for x in result["disassembly"])}

def main():
    out = Path(sys.argv[1])
    suite = {"status":"FAIL","compiler_executed":False,"helper_executed":False,"link_executed":False,"native_executed":False,"compile_authority_used":False,"tool_files_modified":False,"acl_policy_changed":False,"files":[],"run_id":os.environ.get("GITHUB_RUN_ID"),"commit":os.environ.get("GITHUB_SHA"),"image":os.environ.get("ImageVersion")}
    try:
        need(os.name=="nt" and os.environ.get("ImageOS")=="win22" and os.environ.get("RUNNER_ARCH")=="X64" and os.environ.get("ImageVersion") in ("20261129.381.1","20261207.389.1"), "image/arch drift")
        have = OBJDUMP.is_file() and not (OBJDUMP.stat().st_file_attributes & 0x400)
        suite["objdump_available"] = have
        if have:
            need(OBJDUMP.stat().st_size <= 150_000_000, "objdump size budget")
            suite["objdump_sha256"] = sha(OBJDUMP.read_bytes())
        for name,pin in PINS.items():
            deadline()
            suite["files"].append(inspect(name,pin,out,have))
        suite["status"] = "STATIC_XREF_SCAN_COMPLETE_NOT_BEHAVIORAL_PROOF"
    except Exception as exc:
        suite["error"] = repr(exc)
        raise
    finally:
        suite["elapsed_ms"] = round((time.monotonic()-START)*1000)
        save(out/"suite.json",suite)

if __name__=="__main__":
    main()
