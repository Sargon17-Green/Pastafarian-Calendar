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


LLVM=Path(r"C:\Program Files\LLVM")
SDK=Path(r"C:\Program Files (x86)\Windows Kits\10")
MSVC=Path(r"C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Tools\MSVC")
SYSTEM=Path(r"C:\Windows\System32")
BUDGET=512*1024*1024
used=0

def plain(p):
    st=p.lstat()
    need(not(st.st_file_attributes&0x400),"reparse point: "+str(p))
    return st

def identity(p,max_bytes=256*1024*1024,read=False):
    global used
    deadline()
    st=plain(p)
    need(p.is_file() and 0<st.st_size<=max_bytes,"file size/type: "+str(p))
    need(used+st.st_size<=BUDGET,"read budget")
    used+=st.st_size
    if read:
        data=p.read_bytes()
        need(len(data)==st.st_size,"size drift")
        return {"path":str(p),"bytes":len(data),"sha256":sha(data)},data
    h=hashlib.sha256()
    with p.open("rb") as f:
        while True:
            chunk=f.read(1024*1024)
            if not chunk:break
            h.update(chunk)
            deadline()
    need(plain(p).st_size==st.st_size,"size drift")
    return {"path":str(p),"bytes":st.st_size,"sha256":h.hexdigest()}

def folders(p,limit=32):
    if not p.is_dir():return []
    plain(p)
    rows=sorted((x for x in p.iterdir() if x.is_dir()),key=lambda x:x.name.lower())
    need(len(rows)<=limit,"directory count: "+str(p))
    for x in rows:plain(x)
    return rows

def header_tree(p):
    rows=[]
    for root,ds,fs in os.walk(p,followlinks=False):
        ds.sort();fs.sort()
        for d in ds:plain(Path(root)/d)
        for name in fs:
            q=Path(root)/name
            need(len(rows)<4096,"resource file count")
            r=identity(q,4*1024*1024)
            r["relative"]=q.relative_to(p).as_posix()
            rows.append(r)
    return rows

def main():
    out=Path(sys.argv[1])
    suite={"status":"FAIL","run_id":os.environ.get("GITHUB_RUN_ID"),"commit":os.environ.get("GITHUB_SHA"),"image":os.environ.get("ImageVersion"),"compiler_executed":False,"helper_executed":False,"link_executed":False,"native_executed":False,"compile_authority_used":False,"tool_files_modified":False,"acl_policy_changed":False,"installation_performed":False}
    try:
        need(os.name=="nt" and os.environ.get("ImageOS")=="win22" and os.environ.get("RUNNER_ARCH")=="X64" and os.environ.get("ImageVersion") in ("20261129.381.1","20261207.389.1"),"image/arch drift")
        for d in (LLVM,LLVM/"bin",SYSTEM):plain(d)
        exe=LLVM/"bin"/"clang-cl.exe"
        row,data=identity(exe,read=True)
        pe=PE(data)
        im=imports(pe)
        row.update({"machine":"AMD64","pe_format":"PE32+","image_base":pe.base,"import_count":len(im),"imports":[{"slot_rva":hex(k),**v} for k,v in sorted(im.items())]})
        save(out/"candidate.json",row)
        # File observations only; neither loader resolution nor a full transitive closure.
        dependencies=[]
        for dll in sorted({v["dll"].lower() for v in im.values()}):
            need(re.fullmatch(r"[a-z0-9_.-]+\.dll",dll) is not None,"unexpected DLL name")
            candidates=[]
            for root in (LLVM/"bin",SYSTEM):
                f=root/dll
                if f.is_file():
                    candidates.append(identity(f))
            dependencies.append({"import":dll,"candidate_files":candidates,"resolution":"NOT_TESTED","api_set_contract":dll.startswith(("api-ms-","ext-ms-"))})
        save(out/"direct_dependency_candidates.json",dependencies)
        resources=[]
        for version in folders(LLVM/"lib"/"clang",8):
            include=version/"include"
            if include.is_dir():
                plain(include)
                rows=header_tree(include)
                resources.append({"version_directory":version.name,"include":str(include),"files":rows})
        save(out/"resource_headers.json",resources)
        candidates=[]
        for ver in folders(SDK/"Include"):
            for rel in ("um/Windows.h","shared/minwindef.h","ucrt/stdio.h","ucrt/stdint.h"):
                q=ver/rel
                if q.is_file():candidates.append(identity(q,16*1024*1024))
        for ver in folders(SDK/"Lib"):
            for rel in ("um/x64/kernel32.lib","ucrt/x64/ucrt.lib"):
                q=ver/rel
                if q.is_file():candidates.append(identity(q,64*1024*1024))
        for ver in folders(MSVC):
            for rel in ("include/vcruntime.h","include/yvals_core.h","lib/x64/libcmt.lib","lib/x64/vcruntime.lib"):
                q=ver/rel
                if q.is_file():candidates.append(identity(q,64*1024*1024))
        save(out/"sdk_runtime_samples.json",candidates)
        suite.update({"status":"Q1_STATIC_INVENTORY_COMPLETE_NOT_QUALIFIED","candidate":str(exe),"candidate_sha256":row["sha256"],"direct_import_count":len(im),"direct_import_dlls":len(dependencies),"unresolved_static_names":sum(not x["candidate_files"] for x in dependencies),"resource_versions":len(resources),"resource_files":sum(len(x["files"]) for x in resources),"sdk_runtime_sample_files":len(candidates),"limitations":["No compiler invocation, even --version.","Static import names and candidate files do not prove loader resolution, transitive or dynamic dependencies.","SDK and runtime files are selected samples only; not a qualified manifest.","No conclusion about child process behavior or ABI compatibility."]})
    except Exception as exc:
        suite["error"]=repr(exc)
        raise
    finally:
        suite["bytes_read_budget_accounted"]=used
        suite["elapsed_ms"]=round((time.monotonic()-START)*1000)
        save(out/"suite.json",suite)

if __name__=="__main__":
    main()
