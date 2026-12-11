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


def read_rva(pe, rva, n):
    a=pe.to_raw(rva)
    need(a is not None and 0<=a<=len(pe.data)-n,"RVA read bounds")
    need(n==0 or pe.to_raw(rva+n-1)==a+n-1,"RVA crosses section")
    return pe.data[a:a+n]

def cstr(pe,rva,limit=512):
    raw=pe.to_raw(rva)
    need(raw is not None,"string RVA missing")
    stop=pe.data.find(b"\0",raw,min(len(pe.data),raw+limit))
    need(stop>=raw,"unterminated string")
    return pe.data[raw:stop].decode("ascii","replace")

def imports(pe):
    p=struct.unpack_from("<I",pe.data,0x3c)[0]
    o=p+24
    count=struct.unpack_from("<I",pe.data,o+108)[0]
    result={}
    def table(dll, lookup, slot, kind):
        for i in range(8192):
            v=struct.unpack("<Q",read_rva(pe,lookup+8*i,8))[0]
            if not v:
                return
            name="#"+str(v&0xffff) if v&(1<<63) else cstr(pe,v+2)
            key=slot+8*i
            need(key not in result,"duplicate IAT slot")
            result[key]={"dll":dll,"name":name,"kind":kind}
        raise ValueError("thunk limit")
    if count>1:
        rva,size=struct.unpack_from("<II",pe.data,o+112+8)
        if rva:
            need(20<=size<=65536,"import directory size")
            for i in range(min(1024,size//20)):
                oft,stamp,chain,name,ft=struct.unpack("<IIIII",read_rva(pe,rva+20*i,20))
                if not any((oft,stamp,chain,name,ft)):
                    break
                need(name and ft,"invalid import descriptor")
                table(cstr(pe,name),oft or ft,ft,"normal")
            else:
                raise ValueError("missing import terminator")
    if count>13:
        rva,size=struct.unpack_from("<II",pe.data,o+112+13*8)
        if rva:
            need(32<=size<=65536,"delay directory size")
            for i in range(min(1024,size//32)):
                d=struct.unpack("<8I",read_rva(pe,rva+32*i,32))
                if not any(d):
                    break
                need(d[0]&1,"non-RVA delay imports unsupported")
                table(cstr(pe,d[1]),d[4],d[3],"delay")
            else:
                raise ValueError("missing delay import terminator")
    return result

def disassemble(pe,path,start,end):
    deadline()
    need(0<end-start<=8192,"function range budget")
    args=[str(OBJDUMP),"--disassemble","--x86-asm-syntax=intel","--start-address="+hex(pe.base+start),"--stop-address="+hex(pe.base+end),str(path)]
    p=subprocess.run(args,capture_output=True,timeout=8,check=False)
    need(p.returncode==0,"objdump failed: "+p.stderr.decode("utf-8","replace")[:500])
    s=p.stdout.decode("utf-8","replace")
    need(len(s)<=96000,"disassembly output budget")
    return s

def inspect_cl(out):
    path=ROOT/"cl.exe"
    need(path.is_file() and not(path.stat().st_file_attributes&0x400),"cl.exe type")
    data=path.read_bytes()
    need((len(data),sha(data))==PINS["cl.exe"],"cl.exe identity drift")
    pe=PE(data)
    im=imports(pe)
    expected_slot=0x452b8
    decision=pe.containing(0x43416)
    callee=pe.containing(0x43040)
    need(decision==[0x43318,0x4370d],"decision unwind range drift")
    # Missing unwind entries are reported, not replaced with guessed boundaries.
    ranges=[decision]
    if callee is not None and callee not in ranges:
        ranges.append(callee)
    result={"status":"STATIC_IAT_CALLEE_COMPLETE_NOT_BEHAVIORAL_PROOF","cl_sha256":sha(data),"image_base":pe.base,"import_count":len(im),"target_iat_slot":hex(expected_slot),"target_iat_resolution":im.get(expected_slot),"decision_range":decision,"callee_range":callee,"callee_target":hex(0x43040),"ranges":[],"limitations":[]}
    # Inspect decoded instruction bytes, not the nearest-symbol names printed by LLVM.
    # The instruction parser recognizes only direct rel32 calls and RIP-relative IAT calls.
    seen=set()
    for start,end in ranges:
        text=disassemble(pe,path,start,end)
        calls=[]
        data_refs=[]
        for line in text.splitlines():
            m=re.match(r"^\s*([0-9a-fA-F]+):\s+((?:[0-9a-fA-F]{2}\s+)+)(.*)$",line)
            if not m:
                continue
            va=int(m[1],16)
            rva=va-pe.base
            code=bytes.fromhex(m[2])
            if not code or not(start<=rva<end):
                continue
            if code!=read_rva(pe,rva,len(code)):
                raise ValueError("decoded instruction bytes mismatch")
            if len(code)==5 and code[0]==0xe8:
                target=rva+5+struct.unpack_from("<i",code,1)[0]
                calls.append({"rva":hex(rva),"kind":"direct","target":hex(target),"unwind_range":pe.containing(target)})
            elif len(code)==6 and code[:2] in (b"\xff\x15",b"\xff\x25"):
                target=rva+6+struct.unpack_from("<i",code,2)[0]
                calls.append({"rva":hex(rva),"kind":"iat_indirect","slot":hex(target),"import":im.get(target)})
            elif len(code)==7 and 0x40<=code[0]<=0x4f and code[1] in (0x8d,0x8b,0x89) and code[2]&0xc7==5:
                target=rva+7+struct.unpack_from("<i",code,3)[0]
                raw=pe.to_raw(target)
                if raw is not None:
                    chunk=pe.data[raw:raw+160]
                    # Read-only bounded printable candidate, not a verified argument.
                    a=re.match(rb"[\x20-\x7e]{4,}",chunk)
                    u=re.match(rb"(?:[\x20-\x7e]\x00){4,}",chunk)
                    value=(a[0].decode("ascii") if a else u[0].decode("utf-16le") if u else None)
                    if value:
                        data_refs.append({"rva":hex(rva),"target":hex(target),"candidate":value})
        result["ranges"].append({"start":hex(start),"end":hex(end),"calls":calls,"printable_data_candidates":data_refs,"disassembly":text})
    if callee is None:
        result["limitations"].append("No unwind boundary for callee; callee disassembly NOT_RUN")
    if im.get(expected_slot) is None:
        result["limitations"].append("Target IAT slot unresolved")
    result["limitations"].append("Static references and imports alone do not prove supported invocation controls or runtime behavior.")
    save(out/"cl_iat.json",result)
    return {"import_count":len(im),"target_iat_resolution":result["target_iat_resolution"],"ranges":len(result["ranges"]),"callee_range":callee,"limitations":result["limitations"]}

def main():
    out=Path(sys.argv[1])
    suite={"status":"FAIL","compiler_executed":False,"helper_executed":False,"link_executed":False,"native_executed":False,"compile_authority_used":False,"acl_policy_changed":False,"tool_files_modified":False,"run_id":os.environ.get("GITHUB_RUN_ID"),"commit":os.environ.get("GITHUB_SHA"),"image":os.environ.get("ImageVersion")}
    try:
        need(os.name=="nt" and os.environ.get("ImageOS")=="win22" and os.environ.get("RUNNER_ARCH")=="X64" and os.environ.get("ImageVersion") in ("20261129.381.1","20261207.389.1"),"image/arch drift")
        need(OBJDUMP.is_file() and not(OBJDUMP.stat().st_file_attributes&0x400) and OBJDUMP.stat().st_size<=150_000_000,"objdump file check")
        suite["objdump_sha256"]=sha(OBJDUMP.read_bytes())
        need(suite["objdump_sha256"]=="dad81b151bde105292a07c2ccc763f18667715a8fd1f7f2f4c35c8440ec1ed83","objdump identity drift")
        suite["result"]=inspect_cl(out)
        suite["status"]="STATIC_IAT_SCAN_COMPLETE_NOT_BEHAVIORAL_PROOF"
    except Exception as exc:
        suite["error"]=repr(exc)
        raise
    finally:
        suite["elapsed_ms"]=round((time.monotonic()-START)*1000)
        save(out/"suite.json",suite)

if __name__=="__main__":
    main()
